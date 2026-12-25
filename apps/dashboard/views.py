import json
import os
import shutil
import tempfile
import zipfile
from datetime import timedelta

from PIL import Image

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.core.files import File
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import NoReverseMatch, reverse
from django.utils import timezone, translation
from django.utils.text import slugify
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    RedirectView,
    TemplateView,
    UpdateView,
)

from apps.children.models import Child
from apps.core.content import PAGES, UI, t
from apps.core.icons import suggest_icon
from apps.core.home_content import (
    IMAGE_SEED,
    PUBLIC_HOME_SECTIONS,
    SECTIONS,
    TEXT_SEED,
    VALUE_SEED,
    clear_cache,
)
from apps.core.models import (
    AboutPage,
    ChildWelfarePage,
    ChatbotQuestion,
    ChatbotSettings,
    CommunityOutreachPage,
    ContactFormField,
    ContactMessage,
    EducationSupportPage,
    HealthNutritionPage,
    CustomPage,
    CustomPageCta,
    EventAlbum,
    EventPhoto,
    EventType,
    FAQ,
    HeroSlide,
    HomeImage,
    HomeSectionOrder,
    ImpactStat,
    Leader,
    LegalDocument,
    NavColumn,
    NavDropdown,
    NavItem,
    NavLink,
    PageExtraSection,
    PageVisibility,
    PartnershipInquiry,
    PaymentMethod,
    PaymentSettings,
    Program,
    PurposePage,
    Report,
    SafeguardingPolicy,
    SiteSettings,
    SiteText,
    SocialMediaLink,
    SuccessStory,
    Trustee,
    Video,
    VolunteerApplication,
)
from apps.core.contact_email import send_test_email
from apps.core.image_utils import compress_image_file
from apps.core.page_editing import PAGE_URLS, PUBLIC_PAGES, get_page, page_label
from apps.core.sms import send_sms
from apps.core.translate import summarize_for_field
from apps.news.models import Post
from apps.projects.models import DonationPledge, Project
from apps.school.models import SchoolMilestone, SchoolProject
from apps.shop.models import (
    CardPayment,
    FullSponsorshipRequest,
    Order,
    Product,
    RecurringDonation,
    ShopCategory,
    Sponsorship,
)
from apps.shop.notifications import (
    send_delivery_status_notification,
    send_full_sponsorship_approval,
    send_order_confirmation_sms,
    send_payment_confirmation_email,
    send_recurring_reminder,
    send_sponsorship_approval_email,
    send_sponsorship_approval_sms,
)
from apps.team.models import StaffMember

from .forms import (
    AboutApproachFormSet,
    AboutCoreValueFormSet,
    AboutPageForm,
    ChildForm,
    ContactDeliveryForm,
    ContactFormFieldFormSet,
    ContactRecipientFormSet,
    ChildWelfarePageForm,
    ChatbotFaqForm,
    ChatbotSettingsForm,
    CommunityOutreachPageForm,
    CustomPageForm,
    CustomPageCtaFormSet,
    CustomPageSectionFormSet,
    DEFAULT_CTA,
    EducationSupportPageForm,
    HealthNutritionPageForm,
    EventAlbumForm,
    EventPhotoForm,
    EventTypeForm,
    HeroSlideForm,
    HomepageEditorForm,
    ImpactStatForm,
    LeaderForm,
    LegalDocumentForm,
    ManualPaymentForm,
    NavColumnForm,
    NavDropdownForm,
    NavItemForm,
    NavLinkForm,
    NavigationMenuLabelsForm,
    NewsForm,
    OrderDeliveryForm,
    PageEditorForm,
    PageExtraSectionForm,
    PaymentMethodForm,
    PaymentSettingsForm,
    ProductForm,
    ProgramForm,
    PurposePageForm,
    ReportForm,
    ProjectForm,
    SafeguardingPolicyForm,
    SchoolMilestoneForm,
    SchoolProjectForm,
    ShopCategoryForm,
    SiteSettingsForm,
    SocialMediaLinkForm,
    SiteTextForm,
    StaffAuthenticationForm,
    StaffPasswordForm,
    StaffProfileForm,
    SuccessStoryForm,
    TeamForm,
    TrusteeForm,
    VideoForm,
)
from .models import ManualPayment, PageVisit


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    raise_exception = False

    def dispatch(self, request, *args, **kwargs):
        if isinstance(self, ListView):
            self.paginate_by = 5
        return super().dispatch(request, *args, **kwargs)

    def test_func(self):
        user = self.request.user
        return user.is_authenticated and (user.is_staff or user.is_superuser)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            messages.error(
                self.request,
                "Your account does not have staff access. Sign in with a staff account to continue.",
            )
            raise PermissionDenied("Staff access is required to edit this content.")
        return super().handle_no_permission()


class SearchableMixin:
    search_fields = ()

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        if query and self.search_fields:
            lookup = Q()
            for field in self.search_fields:
                lookup |= Q(**{f"{field}__icontains": query})
            queryset = queryset.filter(lookup).distinct()
        return queryset


class SoftDeleteMixin:
    success_message = None

    def form_valid(self, form):
        self.object.soft_delete()
        if self.success_message:
            messages.success(self.request, str(self.success_message))
        return HttpResponseRedirect(self.get_success_url())

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        return self.form_valid(None)


class StaffLoginView(LoginView):
    template_name = "dashboard/login.html"
    authentication_form = StaffAuthenticationForm
    redirect_authenticated_user = True

    def dispatch(self, request, *args, **kwargs):
        with translation.override("en"):
            return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["staff-login"]
        slide = HeroSlide.objects.filter(is_active=True).first()
        context["login_image"] = (
            slide.image_url if slide and slide.image else static("img/hero/hero-1.jpg")
        )
        return context


def _account_forms(request):
    return StaffProfileForm(instance=request.user), StaffPasswordForm(request.user)


def _process_account_post(request):
    action = request.POST.get("action", "profile")
    profile_form = StaffProfileForm(instance=request.user)
    password_form = StaffPasswordForm(request.user)

    if action == "password":
        password_form = StaffPasswordForm(request.user, request.POST)
        if password_form.is_valid():
            password_form.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, "Your password has been changed.")
            return profile_form, password_form, "password", True
        return profile_form, password_form, "password", False

    profile_form = StaffProfileForm(request.POST, request.FILES, instance=request.user)
    if profile_form.is_valid():
        profile_form.save()
        messages.success(request, "Your profile has been updated.")
        return profile_form, password_form, "edit", True
    return profile_form, password_form, "edit", False


class ProfileEditRedirectView(StaffRequiredMixin, RedirectView):
    permanent = False

    def get_redirect_url(self, *args, **kwargs):
        return f"{reverse('dashboard:profile')}?tab=edit"


class AISuggestionView(StaffRequiredMixin, View):
    """Return a shorter, punchier version of staff-written text."""

    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body or b"{}")
        except (ValueError, TypeError):
            return JsonResponse({"error": "Invalid request."}, status=400)

        if payload.get("action") == "icon":
            label = str(payload.get("label") or "").strip()
            context = str(payload.get("context") or "").strip()
            if len(label) > 200 or len(context) > 8000:
                return JsonResponse({"error": "Text is too long for AI icon advice."}, status=400)
            return JsonResponse(suggest_icon(label, context))

        text = str(payload.get("text") or "").strip()
        field_label = str(payload.get("field") or "")
        if not text:
            return JsonResponse({"error": "No text to rewrite."}, status=400)
        if len(text) > 8000:
            return JsonResponse({"error": "Text is too long for AI rewrite."}, status=400)

        return JsonResponse({"text": summarize_for_field(text, field_label)})


class StaffProfileView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/profile.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile_form, password_form = _account_forms(self.request)
        context.update(
            {
                "profile_form": profile_form,
                "password_form": password_form,
                "active_tab": self.request.GET.get("tab", "overview"),
                "profile_stats": {
                    "news": Post.objects.filter(author=self.request.user).count(),
                    "projects": Project.objects.count(),
                    "orders": Order.objects.count(),
                    "messages": ContactMessage.objects.filter(is_read=False).count(),
                },
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        profile_form, password_form, tab, saved = _process_account_post(request)
        if saved:
            return redirect(f"{reverse('dashboard:profile')}?tab={tab}")
        context = self.get_context_data()
        context.update(
            {
                "profile_form": profile_form,
                "password_form": password_form,
                "active_tab": tab,
            }
        )
        return self.render_to_response(context)


ABOUT_FORM_SECTIONS = (
    ("Hero", ("title", "eyebrow", "subtitle", "hero_image", "hero_image_alt")),
    (
        "Our Story",
        (
            "story_eyebrow",
            "story_heading",
            "story_lead",
            "milestone_2002_year",
            "milestone_2002_title",
            "milestone_2002_body",
            "milestone_2007_year",
            "milestone_2007_title",
            "milestone_2007_body",
        ),
    ),
    (
        "Who We Are & Our Responsibility",
        (
            "who_eyebrow",
            "who_heading",
            "who_about_title",
            "who_about_body",
            "who_responsibility_title",
            "who_responsibility_body",
        ),
    ),
    (
        "Vision, Mission & Core Values",
        (
            "vision_title",
            "vision_body",
            "mission_title",
            "mission_body",
            "values_eyebrow",
            "values_heading",
        ),
    ),
    ("Our Approach", ("approach_eyebrow", "approach_heading")),
    (
        "HOCET Secondary School",
        (
            "school_eyebrow",
            "school_heading",
            "school_body",
            "school_button_label",
            "school_url_name",
        ),
    ),
    (
        "Final Call to Action",
        (
            "cta_title",
            "cta_body",
            "cta_primary_label",
            "cta_primary_url_name",
            "cta_secondary_label",
            "cta_secondary_url_name",
        ),
    ),
)


class PurposePageEditView(StaffRequiredMixin, UpdateView):
    model = PurposePage
    form_class = PurposePageForm
    template_name = "dashboard/form.html"

    def get_object(self, queryset=None):
        return PurposePage.load()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {
                    "title": "Our Purpose & Direction",
                    "subtitle": "Edit the mission, vision, principles and commitment shown on the public page.",
                },
                "form_heading": "Edit Purpose & Direction",
                "cancel_url": reverse("dashboard:page_list"),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Purpose & Direction content has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:purpose_page_edit")


class AboutPageEditView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/about_page.html"

    def _forms(self, data=None, files=None):
        instance = AboutPage.load()
        return (
            AboutPageForm(data, files, instance=instance),
            AboutCoreValueFormSet(data, instance=instance, prefix="values"),
            AboutApproachFormSet(data, instance=instance, prefix="approaches"),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form, value_formset, approach_formset = self._forms()
        context.update(
            {
                "form": form,
                "value_formset": value_formset,
                "approach_formset": approach_formset,
                "form_sections": [
                    {
                        "title": title,
                        "fields": [form[name] for name in names],
                    }
                    for title, names in ABOUT_FORM_SECTIONS
                ],
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_hocet_admin:
            raise PermissionDenied

        form, value_formset, approach_formset = self._forms(request.POST, request.FILES)
        if form.is_valid() and value_formset.is_valid() and approach_formset.is_valid():
            form.save()
            value_formset.save()
            approach_formset.save()
            messages.success(request, "About page content has been saved.")
            return redirect("dashboard:about_page_edit")

        context = self.get_context_data()
        context.update(
            {
                "form": form,
                "value_formset": value_formset,
                "approach_formset": approach_formset,
            }
        )
        return self.render_to_response(context)


class StaffSettingsView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/settings.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile_form, password_form = _account_forms(self.request)
        context.update(
            {
                "profile_form": profile_form,
                "password_form": password_form,
                "site_form": SiteSettingsForm(instance=SiteSettings.load()),
                "active_tab": self.request.GET.get("tab", "account"),
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action", "account")

        if action == "site":
            if not request.user.is_hocet_admin:
                raise PermissionDenied
            form = SiteSettingsForm(
                request.POST, request.FILES, instance=SiteSettings.load()
            )
            if form.is_valid():
                form.save()
                cache.delete("hocet_site_settings")
                messages.success(request, "Website settings have been saved.")
                return redirect("dashboard:settings")
            context = self.get_context_data()
            context.update({"site_form": form, "active_tab": "website"})
            return self.render_to_response(context)

        profile_form, password_form, tab, saved = _process_account_post(request)
        if saved:
            return redirect("dashboard:settings")
        context = self.get_context_data()
        context.update(
            {
                "profile_form": profile_form,
                "password_form": password_form,
                "active_tab": tab,
            }
        )
        return self.render_to_response(context)


class StaffDashboardView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["dashboard"]
        context["stats"] = {
            "news": Post.objects.count(),
            "projects": Project.objects.count(),
            "school_projects": SchoolProject.objects.count(),
            "products": Product.objects.count(),
            "orders": Order.objects.count(),
            "team": StaffMember.objects.count(),
            "children": Child.objects.count(),
            "hero": HeroSlide.objects.count(),
            "messages": ContactMessage.objects.filter(is_read=False).count(),
            "pending_orders": Order.objects.filter(is_fulfilled=False).count(),
        }
        context["recent_news"] = Post.objects.select_related("author")[:5]
        context["recent_orders"] = Order.objects.select_related("product")[:5]
        context["active_projects"] = Project.objects.filter(status=Project.Status.ACTIVE)[:5]
        return context


class TrafficAnalyticsView(StaffRequiredMixin, TemplateView):
    """Website traffic overview for the staff portal."""

    template_name = "dashboard/analytics.html"
    allowed_ranges = (7, 30, 90)
    default_range = 30

    def _selected_range(self):
        try:
            value = int(self.request.GET.get("range", self.default_range))
        except (TypeError, ValueError):
            return self.default_range
        return value if value in self.allowed_ranges else self.default_range

    @staticmethod
    def _unique_visitors(queryset):
        return (
            queryset.exclude(ip_address__isnull=True)
            .values("ip_address")
            .distinct()
            .count()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        selected = self._selected_range()

        visits = PageVisit.objects.all()

        week_start = today - timedelta(days=today.weekday())
        last_week_start = week_start - timedelta(days=7)
        month_start = today.replace(day=1)

        context["stats"] = {
            "today": self._unique_visitors(visits.filter(visited_at__date=today)),
            "yesterday": self._unique_visitors(
                visits.filter(visited_at__date=today - timedelta(days=1))
            ),
            "this_week": self._unique_visitors(
                visits.filter(visited_at__date__gte=week_start)
            ),
            "this_month": self._unique_visitors(
                visits.filter(visited_at__date__gte=month_start)
            ),
        }

        start = today - timedelta(days=selected - 1)
        daily_rows = (
            visits.filter(visited_at__date__gte=start, visited_at__date__lte=today)
            .annotate(day=TruncDate("visited_at"))
            .values("day")
            .annotate(visitors=Count("ip_address", distinct=True))
            .order_by("day")
        )
        daily_counts = {row["day"]: row["visitors"] for row in daily_rows}
        days = [start + timedelta(days=offset) for offset in range(selected)]

        context["line_chart"] = {
            "labels": [day.strftime("%d %b") for day in days],
            "values": [daily_counts.get(day, 0) for day in days],
            "label": f"Visitors - last {selected} days",
        }

        this_week = self._unique_visitors(
            visits.filter(visited_at__date__gte=week_start)
        )
        last_week = self._unique_visitors(
            visits.filter(
                visited_at__date__gte=last_week_start,
                visited_at__date__lt=week_start,
            )
        )
        context["bar_chart"] = {
            "labels": ["Last week", "This week"],
            "values": [last_week, this_week],
        }
        context["week_change"] = this_week - last_week

        context["period"] = selected
        context["period_options"] = [
            (value, f"Last {value} Days") for value in self.allowed_ranges
        ]
        context["total_visits"] = visits.count()
        return context



class HomepageEditorView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/homepage.html"

    def _sections(self, form):
        images = {obj.key: obj for obj in HomeImage.objects.all()}
        site = SiteSettings.load()
        sections = []

        for section_key, _swahili_title in SECTIONS:
            items = []

            for key, seed_section, _label, _sw, _en, _kind in TEXT_SEED:
                if seed_section != section_key:
                    continue
                items.append(
                    {
                        "kind": "text",
                        "label": key.replace("_", " ").title(),
                        "main": form[f"text_{key}"],
                        "extras": [],
                    }
                )

            for key, seed_section, _label, default, _alt_sw, _alt_en in IMAGE_SEED:
                if seed_section != section_key:
                    continue
                obj = images.get(key)
                preview = obj.image.url if obj and obj.image else static(default)
                items.append(
                    {
                        "kind": "image",
                        "label": key.replace("_", " ").title(),
                        "main": form[f"image_{key}"],
                        "preview": preview,
                        "extras": [
                            {
                                "label": "Image alt text",
                                "field": form[f"image_alt_{key}"],
                            }
                        ],
                    }
                )

            if section_key == "Values":
                for index in range(1, len(VALUE_SEED) + 1):
                    items.extend(
                        [
                            {
                                "kind": "text",
                                "label": f"Value {index} - title",
                                "main": form[f"value_title_{index}"],
                                "extras": [],
                            },
                            {
                                "kind": "text",
                                "label": f"Value {index} - body",
                                "main": form[f"value_body_{index}"],
                                "extras": [],
                            },
                            {
                                "kind": "select",
                                "label": f"Value {index} - icon",
                                "main": form[f"value_icon_{index}"],
                                "extras": [],
                            },
                        ]
                    )

            if section_key == "Founder":
                items.extend(
                    [
                        {
                            "kind": "text",
                            "label": "Founder name",
                            "main": form["founder_name"],
                            "extras": [],
                        },
                        {
                            "kind": "text",
                            "label": "Founder role",
                            "main": form["founder_role"],
                            "extras": [],
                        },
                        {
                            "kind": "image",
                            "label": "Founder photo",
                            "main": form["founder_photo"],
                            "preview": site.founder_photo_url,
                            "extras": [],
                        },
                    ]
                )

            sections.append({"key": section_key, "title": section_key, "items": items})

        return sections

    def _ensure_section_rows(self):
        for index, (key, _label) in enumerate(PUBLIC_HOME_SECTIONS):
            HomeSectionOrder.objects.get_or_create(key=key, defaults={"order": index})

    def _section_rows(self):
        self._ensure_section_rows()
        rows = []
        for key, label in PUBLIC_HOME_SECTIONS:
            row = HomeSectionOrder.objects.get(key=key)
            if not row.is_visible:
                continue
            rows.append(
                {
                    "pk": row.pk,
                    "key": key,
                    "label": label,
                    "order": row.order,
                    "after_footer": row.after_footer,
                }
            )
        return sorted(rows, key=lambda item: (item["order"], item["key"]))

    def _hidden_rows(self):
        self._ensure_section_rows()
        labels = dict(PUBLIC_HOME_SECTIONS)
        return [
            {"pk": row.pk, "key": row.key, "label": labels.get(row.key, row.key)}
            for row in HomeSectionOrder.objects.filter(is_visible=False)
        ]

    def _save_section_order(self, request):
        self._ensure_section_rows()

        ordered_pks = []
        for value in request.POST.getlist("section-row-pk"):
            if value.isdigit():
                pk = int(value)
                if pk not in ordered_pks:
                    ordered_pks.append(pk)
        if not ordered_pks:
            ordered_pks = list(
                HomeSectionOrder.objects.filter(is_visible=True).values_list(
                    "pk", flat=True
                )
            )

        action = request.POST.get("action", "")
        if action.startswith("delete_section:"):
            try:
                ordered_pks.remove(int(action.split(":", 1)[1]))
            except (ValueError, IndexError):
                pass
        elif action.startswith("restore_section:"):
            try:
                pk = int(action.split(":", 1)[1])
                if pk not in ordered_pks:
                    ordered_pks.append(pk)
            except (ValueError, IndexError):
                pass
        elif action == "add_section":
            key = request.POST.get("add-section-key", "")
            position = request.POST.get("add-section-position", "above")
            try:
                target = int(request.POST.get("add-section-target", ""))
            except ValueError:
                target = 0
            added = HomeSectionOrder.objects.filter(key=key).first()
            if added and key in dict(PUBLIC_HOME_SECTIONS):
                if added.pk in ordered_pks:
                    ordered_pks.remove(added.pk)
                if target in ordered_pks:
                    index = ordered_pks.index(target)
                    if position == "below":
                        index += 1
                else:
                    index = len(ordered_pks)
                ordered_pks.insert(index, added.pk)

        for index, pk in enumerate(ordered_pks):
            HomeSectionOrder.objects.filter(pk=pk).update(order=index, is_visible=True)
        HomeSectionOrder.objects.exclude(pk__in=ordered_pks).update(is_visible=False)

        for pk in ordered_pks:
            HomeSectionOrder.objects.filter(pk=pk).update(
                after_footer="section-after-%s" % pk in request.POST
            )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form = kwargs.get("form") or HomepageEditorForm()
        hidden_rows = self._hidden_rows()
        context["form"] = form
        context["sections"] = self._sections(form)
        context["home_section_rows"] = self._section_rows()
        context["hidden_section_rows"] = hidden_rows
        context["add_section_choices"] = [
            (row["key"], row["label"]) for row in hidden_rows
        ]
        return context

    def post(self, request, *args, **kwargs):
        form = HomepageEditorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            self._save_section_order(request)
            messages.success(request, "Homepage content has been saved and published.")
            return redirect("dashboard:homepage")
        return self.render_to_response(self.get_context_data(form=form))


SITE_PAGE_EDITORS = [
    ("Home", "core:home", "dashboard:homepage", "Homepage editor"),
    ("About HOCET", "core:about", "dashboard:about_page_edit", "About editor"),
    ("Mission & Vision", "core:about_mission_vision", "dashboard:purpose_page_edit", "Purpose editor"),
    ("Child Welfare", "core:program_child_welfare", "dashboard:child_welfare_edit", "Page editor"),
    ("Education Support", "core:program_education_support", "dashboard:education_support_edit", "Page editor"),
    ("Health & Nutrition", "core:program_health_nutrition", "dashboard:health_nutrition_edit", "Page editor"),
    ("Community Outreach", "core:program_community", "dashboard:community_outreach_edit", "Page editor"),
    ("News", "news:list", "dashboard:news_list", "News editor"),
    ("News article", "news:list", "dashboard:news_list", "News editor"),
    ("Shop", "shop:list", "dashboard:product_list", "Products editor"),
    ("Product", "shop:list", "dashboard:product_list", "Products editor"),
    ("School Projects", "school:projects", "dashboard:school_project_list", "School projects editor"),
    ("School Project", "school:projects", "dashboard:school_project_list", "School projects editor"),
    ("Programs", "core:work", "dashboard:program_list", "Programs editor"),
    ("Program", "core:work", "dashboard:program_list", "Programs editor"),
    ("Sponsor a Child", "core:sponsor_child", "dashboard:child_list", "Children editor"),
    ("Child profile", "core:sponsor_child", "dashboard:child_list", "Children editor"),
    ("Events & Photos", "core:gallery_events", "dashboard:event_list", "Events editor"),
    ("Leadership", "core:about_leadership", "dashboard:leader_list", "Leaders editor"),
    ("Board of Trustees", "core:about_board", "dashboard:trustee_list", "Trustees editor"),
    ("Legal Documents", "core:about_legal", "dashboard:legal_document_list", "Documents editor"),
    ("Success Stories", "core:success_stories", "dashboard:success_story_list", "Stories editor"),
    ("Video Gallery", "core:video_gallery", "dashboard:video_list", "Videos editor"),
    ("Reports", "core:transparency", "dashboard:report_list", "Reports editor"),
    ("Impact Statistics", "core:impact", "dashboard:impact_list", "Statistics editor"),
    ("Partnership Inquiries", "core:partner", "dashboard:partner_inquiry_list", "Inquiries"),
    ("Volunteer Applications", "core:volunteer", "dashboard:volunteer_list", "Applications"),
]


def _site_page_entries():
    entries = []
    for key, label, _group in PUBLIC_PAGES:
        try:
            url = reverse(PAGE_URLS[key]) if key in PAGE_URLS else ""
        except NoReverseMatch:
            url = ""
        edit_name = "dashboard:about_page_edit" if key == "about" else "dashboard:page_edit"
        kwargs = {} if key == "about" else {"page_key": key}
        try:
            edit_url = reverse(edit_name, kwargs=kwargs)
        except NoReverseMatch:
            edit_url = ""
        entries.append(
            {"label": label, "url": url, "edit_url": edit_url, "edit_label": "Page editor", "group": "Standard pages"}
        )
    for label, url_name, edit_name, edit_label in SITE_PAGE_EDITORS:
        try:
            url = reverse(url_name)
        except NoReverseMatch:
            continue
        try:
            edit_url = reverse(edit_name)
        except NoReverseMatch:
            continue
        entries.append(
            {"label": label, "url": url, "edit_url": edit_url, "edit_label": edit_label, "group": "Managed pages"}
        )
    for page in CustomPage.objects.all().order_by("order", "title"):
        try:
            edit_url = reverse("dashboard:custom_page_edit", kwargs={"pk": page.pk})
        except NoReverseMatch:
            edit_url = ""
        entries.append(
            {
                "label": page.title,
                "url": page.get_absolute_url(),
                "edit_url": edit_url,
                "edit_label": "Custom page editor",
                "group": "Custom pages",
            }
        )
    return entries


class PageListView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/pages.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        grouped = {}
        for key, label, group in PUBLIC_PAGES:
            grouped.setdefault(group, []).append({"key": key, "label": label})
        context["page_groups"] = [
            {"name": name, "pages": pages} for name, pages in grouped.items()
        ]
        context["total_pages"] = len(PUBLIC_PAGES)
        custom = list(CustomPage.objects.all().order_by("order", "title"))
        grouped_custom = {}
        for page in custom:
            label = (
                page.get_nav_menu_display()
                if page.nav_menu != "none"
                else "Not in a menu"
            )
            grouped_custom.setdefault(label, []).append(page)
        context["custom_pages"] = custom
        context["custom_page_groups"] = [
            {"name": name, "pages": pages} for name, pages in grouped_custom.items()
        ]
        context["nav_count"] = NavItem.objects.count()
        all_entries = _site_page_entries()
        grouped_entries = {}
        for entry in all_entries:
            grouped_entries.setdefault(entry["group"], []).append(entry)
        context["all_site_pages"] = all_entries
        context["site_page_groups"] = [
            {"name": name, "pages": pages} for name, pages in grouped_entries.items()
        ]
        return context


class PageEditorView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/page_editor.html"

    def _key(self):
        key = self.kwargs.get("page_key", "")
        if key not in {item[0] for item in PUBLIC_PAGES}:
            raise Http404("Unknown page")
        return key

    def _contact_extras(self, data=None):
        if self.kwargs.get("page_key", "") != "contact":
            return None, None, None
        return (
            ContactFormFieldFormSet(data, prefix="form_fields"),
            ContactRecipientFormSet(data, prefix="recipients"),
            ContactDeliveryForm(data, instance=SiteSettings.load()),
        )

    @staticmethod
    def _save_contact_formset(formset):
        for form in formset.forms:
            cleaned = form.cleaned_data
            if not cleaned:
                continue
            if cleaned.get("DELETE"):
                if form.instance.pk:
                    form.instance.soft_delete()
                continue
            if form.has_changed():
                form.save()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        key = self._key()
        form = kwargs.get("form") or PageEditorForm(key)
        extras = kwargs.get("extras") or self._contact_extras()
        context.update(
            {
                "form": form,
                "page_key": key,
                "page_label": page_label(key),
                "groups": form.groups,
                "section_rows": form.section_rows,
                "public_page": get_page(key),
                "page_url": reverse(PAGE_URLS[key]) if key in PAGE_URLS else "",
                "all_pages": PUBLIC_PAGES,
                "form_fields_formset": extras[0],
                "recipients_formset": extras[1],
                "delivery_form": extras[2],
            }
        )
        return context

    def get(self, request, *args, **kwargs):
        if self.kwargs.get("page_key") == "about":
            return redirect("dashboard:about_page_edit")
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        key = self._key()
        if key == "about":
            return redirect("dashboard:about_page_edit")
        form = PageEditorForm(key, request.POST, request.FILES)
        field_formset, recipient_formset, delivery_form = self._contact_extras(
            request.POST
        )
        extras_valid = True
        if field_formset is not None:
            extras_valid = (
                field_formset.is_valid()
                and recipient_formset.is_valid()
                and delivery_form.is_valid()
            )
        if form.is_valid() and extras_valid:
            form.save()
            if field_formset is not None:
                self._save_contact_formset(field_formset)
                self._save_contact_formset(recipient_formset)
                delivery_form.save()
                cache.delete("hocet_site_settings")
            messages.success(request, f"{page_label(key)} page has been saved and published.")
            if field_formset is not None:
                messages.success(
                    request,
                    "Contact form fields, recipients and email delivery settings have been saved.",
                )
            return redirect("dashboard:page_edit", page_key=key)
        return self.render_to_response(
            self.get_context_data(
                form=form,
                extras=(field_formset, recipient_formset, delivery_form),
            )
        )


class ContactTestEmailView(StaffRequiredMixin, View):
    """Send a test message to the configured contact recipients."""

    def post(self, request, *args, **kwargs):
        sent, error = send_test_email()
        if error:
            messages.error(
                request,
                f"The test email could not be sent: {error}. "
                "Check the email settings and try again.",
            )
        else:
            messages.success(
                request,
                f"Test email sent to {sent} recipient(s). "
                "Your contact form email delivery is working.",
            )
        return redirect("dashboard:page_edit", page_key="contact")


class _CustomPageEditorMixin:
    template_name = "dashboard/custom_page_form.html"
    form_class = CustomPageForm

    def _section_formset(self, instance):
        if self.request.method == "POST":
            return CustomPageSectionFormSet(
                self.request.POST,
                self.request.FILES,
                instance=instance,
                prefix="sections",
            )
        return CustomPageSectionFormSet(instance=instance, prefix="sections")

    def _cta_formset(self, instance):
        if self.request.method == "POST":
            return CustomPageCtaFormSet(
                self.request.POST, instance=instance, prefix="cta"
            )
        formset = CustomPageCtaFormSet(instance=instance, prefix="cta")
        if not (instance.pk and instance.cta_boxes.exists()):
            formset.extra = 1
            formset.initial = [dict(DEFAULT_CTA)]
        return formset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "section_formset" not in context:
            context["section_formset"] = self._section_formset(
                getattr(self, "object", None) or CustomPage()
            )
        if "cta_formset" not in context:
            context["cta_formset"] = self._cta_formset(
                getattr(self, "object", None) or CustomPage()
            )
        return context

    def form_invalid(self, form, section_formset=None, cta_formset=None):
        context = self.get_context_data(form=form)
        if section_formset is not None:
            context["section_formset"] = section_formset
        if cta_formset is not None:
            context["cta_formset"] = cta_formset
        return self.render_to_response(context)

    def _save_sections(self, form, section_formset, cta_formset):
        self.object = form.save()
        section_formset.instance = self.object
        section_formset.save()
        cta_formset.instance = self.object
        cta_formset.save()


class CustomPageCreateView(_CustomPageEditorMixin, StaffRequiredMixin, CreateView):
    model = CustomPage

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_heading"] = "New Page"
        context["cancel_url"] = reverse("dashboard:page_list")
        return context

    def post(self, request, *args, **kwargs):
        self.object = None
        form = self.get_form()
        instance = CustomPage()
        section_formset = self._section_formset(instance)
        cta_formset = self._cta_formset(instance)
        cta_valid = cta_formset.is_valid()
        if form.is_valid() and section_formset.is_valid() and cta_valid:
            return self.form_valid(form, section_formset, cta_formset)
        return self.form_invalid(form, section_formset, cta_formset)

    def form_valid(self, form, section_formset, cta_formset):
        self._save_sections(form, section_formset, cta_formset)
        if not self.object.cta_boxes.exists():
            defaults = {
                key: value for key, value in DEFAULT_CTA.items() if key != "show_buttons"
            }
            CustomPageCta.objects.create(page=self.object, **defaults)
        messages.success(self.request, "Page has been created.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("dashboard:custom_page_edit", kwargs={"pk": self.object.pk})


class CustomPageUpdateView(_CustomPageEditorMixin, StaffRequiredMixin, UpdateView):
    model = CustomPage

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_heading"] = f"Edit: {self.object.title}"
        context["cancel_url"] = reverse("dashboard:page_list")
        context["preview_url"] = self.object.get_absolute_url()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        section_formset = self._section_formset(self.object)
        cta_formset = self._cta_formset(self.object)
        cta_valid = cta_formset.is_valid()
        if form.is_valid() and section_formset.is_valid() and cta_valid:
            return self.form_valid(form, section_formset, cta_formset)
        return self.form_invalid(form, section_formset, cta_formset)

    def form_valid(self, form, section_formset, cta_formset):
        self._save_sections(form, section_formset, cta_formset)
        messages.success(self.request, "Page has been saved and published.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("dashboard:custom_page_edit", kwargs={"pk": self.object.pk})


class CustomPageDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = CustomPage
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["page_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Page"}
        context["cancel_url"] = reverse("dashboard:page_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:page_list")


def _unique_slug(name, model, exclude_pk=None):
    base = slugify(name) or "event"
    slug = base
    index = 2
    while True:
        queryset = model.all_objects.filter(slug=slug)
        if exclude_pk:
            queryset = queryset.exclude(pk=exclude_pk)
        if not queryset.exists():
            return slug
        slug = f"{base}-{index}"
        index += 1


class EventTypeListView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/events.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        categories = list(EventType.objects.all())
        requested = self.request.GET.get("category", "")
        selected = next((item for item in categories if item.slug == requested), None)
        if selected is None and categories:
            selected = categories[0]

        context["page"] = {"title": "Events & Gallery"}
        context["categories"] = categories
        context["selected_category"] = selected
        context["albums"] = selected.albums.all() if selected else []
        context["total_events"] = EventAlbum.objects.count()
        context["total_photos"] = EventPhoto.objects.count()
        return context


class EventTypeCreateView(StaffRequiredMixin, CreateView):
    model = EventType
    form_class = EventTypeForm
    template_name = "dashboard/event_type_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "New Event Category"}
        context["form_heading"] = "New Event Category"
        context["cancel_url"] = reverse("dashboard:event_list")
        return context

    def form_valid(self, form):
        form.instance.slug = _unique_slug(form.instance.name, EventType)
        messages.success(self.request, "Event category has been created.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:event_list")


class EventTypeUpdateView(StaffRequiredMixin, UpdateView):
    model = EventType
    form_class = EventTypeForm
    template_name = "dashboard/event_type_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": f"Edit: {self.object.name}"}
        context["form_heading"] = f"Edit: {self.object.name}"
        context["cancel_url"] = reverse("dashboard:event_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Event category has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:event_list")


class EventTypeDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = EventType
    template_name = "dashboard/event_confirm_delete.html"
    success_message = "Event category moved to the Trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Event Category"}
        context["cancel_url"] = reverse("dashboard:event_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:event_list")


class EventAlbumCreateView(StaffRequiredMixin, CreateView):
    model = EventAlbum
    form_class = EventAlbumForm
    template_name = "dashboard/event_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Event"}
        context["form_heading"] = "Add Event"
        context["cancel_url"] = reverse("dashboard:event_list")
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.request.method == "GET":
            type_pk = self.kwargs.get("pk") or self.request.GET.get("type")
            kwargs["initial"] = {"event_type": type_pk}
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Event has been created. Upload its photos next.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:event_photos", kwargs={"pk": self.object.pk})


class EventAlbumUpdateView(StaffRequiredMixin, UpdateView):
    model = EventAlbum
    form_class = EventAlbumForm
    template_name = "dashboard/event_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": f"Edit: {self.object}"}
        context["form_heading"] = f"Edit: {self.object}"
        context["cancel_url"] = reverse("dashboard:event_photos", kwargs={"pk": self.object.pk})
        return context

    def form_valid(self, form):
        messages.success(self.request, "Event has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:event_photos", kwargs={"pk": self.object.pk})


class EventAlbumDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = EventAlbum
    template_name = "dashboard/event_confirm_delete.html"
    success_message = "Event moved to the Trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Event"}
        context["cancel_url"] = reverse("dashboard:event_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:event_list")


class EventPhotosView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/event_photos.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        album = get_object_or_404(
            EventAlbum.objects.select_related("event_type"), pk=self.kwargs["pk"]
        )
        context["page"] = {"title": f"Photos: {album}"}
        context["album"] = album
        context["photos"] = EventPhoto.objects.filter(album=album)
        return context


class EventPhotoUploadView(StaffRequiredMixin, View):
    def post(self, request, pk):
        album = get_object_or_404(EventAlbum, pk=pk)
        uploads = [upload for upload in request.FILES.getlist("images") if upload]
        if not uploads:
            messages.warning(request, "Choose at least one photo to upload.")
            return redirect("dashboard:event_photos", pk=album.pk)

        for index, upload in enumerate(uploads):
            name = upload.name.rsplit(".", 1)[0]
            title = name.replace("_", " ").replace("-", " ").strip().title()
            image = compress_image_file(upload, max_kb=500, allow_download=True)
            EventPhoto.objects.create(album=album, image=image, title=title, order=index)
        messages.success(request, f"{len(uploads)} photo(s) uploaded and published.")
        return redirect("dashboard:event_photos", pk=album.pk)


class EventPhotoZipUploadView(StaffRequiredMixin, View):
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
    max_files = 300

    def post(self, request, pk):
        album = get_object_or_404(EventAlbum, pk=pk)
        upload = request.FILES.get("zip_file")
        if not upload or not upload.name.lower().endswith(".zip"):
            messages.error(request, "Choose a .zip file containing the photos.")
            return redirect("dashboard:event_photos", pk=album.pk)
        if upload.size > 60 * 1024 * 1024:
            messages.error(request, "The ZIP file is too large (maximum 60MB).")
            return redirect("dashboard:event_photos", pk=album.pk)

        added = 0
        skipped = 0
        with tempfile.TemporaryDirectory() as temporary:
            root = os.path.abspath(temporary)
            try:
                with zipfile.ZipFile(upload) as archive:
                    for info in archive.infolist():
                        if added >= self.max_files:
                            skipped += 1
                            continue
                        if info.is_dir() or info.filename.startswith(("__MACOSX", ".")):
                            continue
                        filename = os.path.basename(info.filename)
                        extension = os.path.splitext(filename)[1].lower()
                        if extension not in self.allowed_extensions:
                            skipped += 1
                            continue
                        target = os.path.abspath(os.path.join(root, filename))
                        if not target.startswith(root + os.sep):
                            skipped += 1
                            continue
                        with archive.open(info) as source, open(target, "wb") as output:
                            shutil.copyfileobj(source, output)
                        try:
                            with Image.open(target) as image:
                                image.verify()
                        except Exception:
                            skipped += 1
                            continue
                        title = os.path.splitext(filename)[0]
                        title = title.replace("_", " ").replace("-", " ").strip().title()
                        with open(target, "rb") as photo_file:
                            EventPhoto.objects.create(
                                album=album,
                                image=File(photo_file, name=filename),
                                title=title,
                                order=added,
                            )
                        added += 1
            except zipfile.BadZipFile:
                messages.error(request, "The file is not a valid ZIP archive.")
                return redirect("dashboard:event_photos", pk=album.pk)

        if added:
            messages.success(request, f"{added} photo(s) imported from the ZIP file.")
        else:
            messages.warning(request, "No photos were found inside the ZIP file.")
        if skipped:
            messages.info(request, f"{skipped} file(s) were skipped.")
        return redirect("dashboard:event_photos", pk=album.pk)


class EventPhotoUpdateView(StaffRequiredMixin, UpdateView):
    model = EventPhoto
    form_class = EventPhotoForm
    template_name = "dashboard/event_photo_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Edit Photo"}
        context["form_heading"] = "Edit Photo"
        context["cancel_url"] = reverse("dashboard:event_photos", kwargs={"pk": self.object.album_id})
        return context

    def form_valid(self, form):
        if "image" in form.changed_data and form.instance.image:
            form.instance.image = compress_image_file(
                form.instance.image,
                max_kb=500,
                allow_download=form.instance.allow_download,
                prefer_webp=True,
            )
        messages.success(self.request, "Photo details have been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:event_photos", kwargs={"pk": self.object.album_id})


class EventPhotoDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = EventPhoto
    template_name = "dashboard/event_confirm_delete.html"
    success_message = "Photo moved to the Trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Photo"}
        context["cancel_url"] = reverse("dashboard:event_photos", kwargs={"pk": self.object.album_id})
        return context

    def get_success_url(self):
        return reverse("dashboard:event_photos", kwargs={"pk": self.object.album_id})


class NavigationManageView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/navigation.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("menu_label_form", NavigationMenuLabelsForm())
        items = NavItem.objects.select_related("page")
        grouped = {}
        for item in items:
            grouped.setdefault(item.get_menu_display(), []).append(
                {
                    "label": item.name,
                    "icon": item.icon,
                    "link": item.link,
                    "pk": item.pk,
                    "is_active": item.is_active,
                    "is_page": False,
                    "edit_url": reverse("dashboard:nav_edit", kwargs={"pk": item.pk}),
                    "delete_url": reverse(
                        "dashboard:nav_delete", kwargs={"pk": item.pk}
                    ),
                }
            )
        pages = CustomPage.objects.filter(
            status=CustomPage.Status.PUBLISHED, show_in_nav=True
        ).exclude(nav_menu="none").order_by("order", "title")
        for page in pages:
            grouped.setdefault(page.get_nav_menu_display(), []).append(
                {
                    "label": page.nav_label or page.title,
                    "icon": "",
                    "link": page.get_absolute_url(),
                    "pk": page.pk,
                    "is_active": True,
                    "is_page": True,
                    "edit_url": reverse(
                        "dashboard:custom_page_edit", kwargs={"pk": page.pk}
                    ),
                    "delete_url": None,
                }
            )
        context["menu_groups"] = [
            {"label": label, "items": group} for label, group in grouped.items()
        ]
        context["total_items"] = items.count() + pages.count()
        context["nav_dropdowns"] = NavDropdown.objects.prefetch_related(
            "columns__links", "links"
        ).order_by("order", "pk")
        return context

    def post(self, request, *args, **kwargs):
        form = NavigationMenuLabelsForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Menu names have been saved and published.")
            return redirect("dashboard:navigation")
        return self.render_to_response(
            self.get_context_data(menu_label_form=form)
        )


class NavItemCreateView(StaffRequiredMixin, CreateView):
    model = NavItem
    form_class = NavItemForm
    template_name = "dashboard/nav_item_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_heading"] = "New Navigation Link"
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Navigation link has been added.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavItemUpdateView(StaffRequiredMixin, UpdateView):
    model = NavItem
    form_class = NavItemForm
    template_name = "dashboard/nav_item_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_heading"] = f"Edit: {self.object.name}"
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Navigation link has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavItemDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = NavItem
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Navigation Link"}
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        name = self.object.name
        response = super().form_valid(form)
        clear_cache()
        messages.success(
            self.request,
            f"{name} has been removed from the menu. You can restore it from the Trash.",
        )
        return response

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavbarObjectMixin:
    template_name = "dashboard/form.html"
    form_heading = ""
    success_message = "Navbar has been updated."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": self.form_heading}
        context["form_heading"] = self.form_heading
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        messages.success(self.request, self.success_message)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavDropdownCreateView(StaffRequiredMixin, NavbarObjectMixin, CreateView):
    model = NavDropdown
    form_class = NavDropdownForm
    form_heading = "New Navbar Dropdown"
    success_message = "Navbar dropdown has been created."


class NavDropdownUpdateView(StaffRequiredMixin, NavbarObjectMixin, UpdateView):
    model = NavDropdown
    form_class = NavDropdownForm
    success_message = "Navbar dropdown has been saved."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.form_heading = f"Edit Dropdown: {self.object.title}"
        context["page"] = {"title": self.form_heading}
        context["form_heading"] = self.form_heading
        return context


class NavDropdownDeleteView(StaffRequiredMixin, DeleteView):
    model = NavDropdown
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Navbar Dropdown"}
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Navbar dropdown has been deleted.")
        return response

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavColumnCreateView(StaffRequiredMixin, NavbarObjectMixin, CreateView):
    model = NavColumn
    form_class = NavColumnForm
    form_heading = "New Navbar Column"
    success_message = "Navbar column has been created."

    def get_initial(self):
        initial = super().get_initial()
        dropdown_id = self.request.GET.get("dropdown")
        if dropdown_id:
            initial["dropdown"] = dropdown_id
        return initial


class NavColumnUpdateView(StaffRequiredMixin, NavbarObjectMixin, UpdateView):
    model = NavColumn
    form_class = NavColumnForm
    success_message = "Navbar column has been saved."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.form_heading = f"Edit Column: {self.object.title}"
        context["page"] = {"title": self.form_heading}
        context["form_heading"] = self.form_heading
        return context


class NavColumnDeleteView(StaffRequiredMixin, DeleteView):
    model = NavColumn
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Navbar Column"}
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Navbar column has been deleted.")
        return response

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavLinkCreateView(StaffRequiredMixin, NavbarObjectMixin, CreateView):
    model = NavLink
    form_class = NavLinkForm
    form_heading = "New Navbar Link"
    success_message = "Navbar link has been created."

    def get_initial(self):
        initial = super().get_initial()
        if self.request.GET.get("column"):
            initial["column"] = self.request.GET.get("column")
        if self.request.GET.get("dropdown"):
            initial["dropdown"] = self.request.GET.get("dropdown")
        return initial


class NavLinkUpdateView(StaffRequiredMixin, NavbarObjectMixin, UpdateView):
    model = NavLink
    form_class = NavLinkForm
    success_message = "Navbar link has been saved."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.form_heading = f"Edit Link: {self.object.title}"
        context["page"] = {"title": self.form_heading}
        context["form_heading"] = self.form_heading
        return context


class NavLinkDeleteView(StaffRequiredMixin, DeleteView):
    model = NavLink
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Navbar Link"}
        context["cancel_url"] = reverse("dashboard:navigation")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Navbar link has been deleted.")
        return response

    def get_success_url(self):
        return reverse("dashboard:navigation")


class NavOrderMoveView(StaffRequiredMixin, View):
    models = {"dropdown": NavDropdown, "column": NavColumn, "link": NavLink}

    def get(self, request, kind, pk, direction):
        model = self.models.get(kind)
        if model is None:
            raise Http404
        obj = get_object_or_404(model, pk=pk)
        siblings = model.objects.all()
        if kind == "column":
            siblings = siblings.filter(dropdown_id=obj.dropdown_id)
        elif kind == "link":
            if obj.column_id:
                siblings = siblings.filter(column_id=obj.column_id)
            else:
                siblings = siblings.filter(dropdown_id=obj.dropdown_id, column__isnull=True)
        siblings = list(siblings.order_by("order", "pk"))
        index = next((i for i, row in enumerate(siblings) if row.pk == obj.pk), None)
        if index is not None:
            swap = index - 1 if direction == "up" else index + 1
            if 0 <= swap < len(siblings):
                siblings[index], siblings[swap] = siblings[swap], siblings[index]
                for position, row in enumerate(siblings):
                    if row.order != position:
                        row.order = position
                        row.save(update_fields=["order"])
        return redirect("dashboard:navigation")


class PaymentMethodManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = PaymentMethod
    search_fields = ("name", "account_number", "account_name")
    template_name = "dashboard/payment_method_list.html"
    context_object_name = "payment_methods"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Payment Methods",
            "subtitle": "Manage the donation numbers and logos shown on the Donate pages.",
        }
        return context


class PaymentMethodCreateView(StaffRequiredMixin, CreateView):
    model = PaymentMethod
    form_class = PaymentMethodForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Payment Method"}
        context["form_heading"] = "Add Payment Method"
        context["cancel_url"] = reverse("dashboard:payment_method_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Payment method has been added.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:payment_method_list")


class PaymentMethodUpdateView(StaffRequiredMixin, UpdateView):
    model = PaymentMethod
    form_class = PaymentMethodForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": f"Edit: {self.object.name}"}
        context["form_heading"] = f"Edit: {self.object.name}"
        context["cancel_url"] = reverse("dashboard:payment_method_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Payment method has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:payment_method_list")


class PaymentMethodDeleteView(StaffRequiredMixin, DeleteView):
    model = PaymentMethod
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Payment Method"}
        context["cancel_url"] = reverse("dashboard:payment_method_list")
        return context

    def form_valid(self, form):
        name = self.object.name
        response = super().form_valid(form)
        messages.success(self.request, f"{name} has been deleted.")
        return response

    def get_success_url(self):
        return reverse("dashboard:payment_method_list")


class PaymentSettingsUpdateView(StaffRequiredMixin, UpdateView):
    model = PaymentSettings
    form_class = PaymentSettingsForm
    template_name = "dashboard/payment_settings.html"

    def get_object(self, queryset=None):
        return PaymentSettings.load()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Payment Settings",
            "subtitle": "Numbers shown on the shop delivery status page.",
        }
        context["cancel_url"] = reverse("dashboard:payment_method_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Payment settings have been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:payment_settings")


class SocialMediaLinkManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = SocialMediaLink
    search_fields = ("platform", "url")
    template_name = "dashboard/social_link_list.html"
    context_object_name = "social_links"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Social Media",
            "subtitle": "Links shown in the website header and footer.",
        }
        return context


class SocialMediaLinkCreateView(StaffRequiredMixin, CreateView):
    model = SocialMediaLink
    form_class = SocialMediaLinkForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Social Media Link"}
        context["form_heading"] = "Add Social Media Link"
        context["cancel_url"] = reverse("dashboard:social_link_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Social media link has been added.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:social_link_list")


class SocialMediaLinkUpdateView(StaffRequiredMixin, UpdateView):
    model = SocialMediaLink
    form_class = SocialMediaLinkForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": f"Edit: {self.object.get_platform_display()}"}
        context["form_heading"] = f"Edit: {self.object.get_platform_display()}"
        context["cancel_url"] = reverse("dashboard:social_link_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Social media link has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:social_link_list")


class SocialMediaLinkDeleteView(StaffRequiredMixin, DeleteView):
    model = SocialMediaLink
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Social Media Link"}
        context["cancel_url"] = reverse("dashboard:social_link_list")
        return context

    def form_valid(self, form):
        name = self.object.get_platform_display()
        response = super().form_valid(form)
        messages.success(self.request, f"{name} link has been deleted.")
        return response

    def get_success_url(self):
        return reverse("dashboard:social_link_list")


class NewsManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Post
    template_name = "dashboard/news_list.html"
    context_object_name = "posts"
    search_fields = ("title", "slug", "content")

    def get_queryset(self):
        queryset = super().get_queryset().select_related("author")
        published = self.request.GET.get("published")
        if published in ("1", "0"):
            queryset = queryset.filter(is_published=published == "1")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["news-manage"]
        return context


class NewsCreateView(StaffRequiredMixin, CreateView):
    model = Post
    form_class = NewsForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["news-create"]
        context["form_heading"] = UI["add_news"]
        context["cancel_url"] = reverse("dashboard:news_list")
        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, str(UI["news_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:news_list")


class NewsUpdateView(StaffRequiredMixin, UpdateView):
    model = Post
    form_class = NewsForm
    template_name = "dashboard/form.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["news-edit"]
        context["form_heading"] = UI["edit_news"]
        context["cancel_url"] = reverse("dashboard:news_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["news_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:news_list")


class NewsDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Post
    template_name = "dashboard/confirm_delete.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    success_message = UI["news_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["news-manage"]
        context["cancel_url"] = reverse("dashboard:news_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:news_list")


class ProjectManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Project
    template_name = "dashboard/project_list.html"
    context_object_name = "projects"
    search_fields = ("title", "title_en", "summary")

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get("status")
        if status in (Project.Status.ACTIVE, Project.Status.COMPLETED):
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["projects-manage"]
        return context


class ProjectCreateView(StaffRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["projects-create"]
        context["form_heading"] = UI["add_project"]
        context["cancel_url"] = reverse("dashboard:project_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["project_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:project_list")


class ProjectUpdateView(StaffRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["projects-edit"]
        context["form_heading"] = UI["edit_project"]
        context["cancel_url"] = reverse("dashboard:project_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["project_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:project_list")


class ProjectDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Project
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["project_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["projects-manage"]
        context["cancel_url"] = reverse("dashboard:project_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:project_list")


class SchoolProjectManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = SchoolProject
    template_name = "dashboard/school_project_list.html"
    context_object_name = "school_projects"
    search_fields = ("name", "name_en", "description")

    def get_queryset(self):
        queryset = super().get_queryset().select_related("product")
        active = self.request.GET.get("active")
        if active in ("1", "0"):
            queryset = queryset.filter(is_active=active == "1")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["school-projects-manage"]
        return context


class SchoolProjectCreateView(StaffRequiredMixin, CreateView):
    model = SchoolProject
    form_class = SchoolProjectForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["school-projects-create"]
        context["form_heading"] = UI["add_school_project"]
        context["cancel_url"] = reverse("dashboard:school_project_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["school_project_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:school_project_list")


class SchoolProjectUpdateView(StaffRequiredMixin, UpdateView):
    model = SchoolProject
    form_class = SchoolProjectForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["school-projects-edit"]
        context["form_heading"] = UI["edit_school_project"]
        context["cancel_url"] = reverse("dashboard:school_project_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["school_project_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:school_project_list")


class SchoolProjectDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = SchoolProject
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["school_project_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["school-projects-manage"]
        context["cancel_url"] = reverse("dashboard:school_project_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:school_project_list")


class SchoolProjectToggleView(StaffRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(SchoolProject, pk=pk)
        project.is_active = not project.is_active
        project.save(update_fields=["is_active", "updated_at"])
        messages.success(self.request, str(UI["school_project_saved"]))
        return redirect("dashboard:school_project_list")


class ProductManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Product
    template_name = "dashboard/product_list.html"
    context_object_name = "products"
    search_fields = ("title", "summary")

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.GET.get("category")
        if category in dict(Product.Category.choices):
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["products-manage"]
        return context


class ProductCreateView(StaffRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["products-create"]
        context["form_heading"] = UI["add_product"]
        context["cancel_url"] = reverse("dashboard:product_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["product_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:product_list")


class ProductUpdateView(StaffRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["products-edit"]
        context["form_heading"] = UI["edit_product"]
        context["cancel_url"] = reverse("dashboard:product_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["product_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:product_list")


class ProductDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Product
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["product_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["products-manage"]
        context["cancel_url"] = reverse("dashboard:product_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:product_list")


TEAM_GROUPS = [
    (StaffMember.Group.HEADQUARTERS, "Headquarters Team"),
    (StaffMember.Group.SCHOOL_LEADERSHIP, "HOCET Secondary Team"),
    (StaffMember.Group.TEACHER, "Teachers"),
]


class ShopCategoryManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = ShopCategory
    search_fields = ("name", "description", "slug")
    template_name = "dashboard/shop_category_list.html"
    context_object_name = "categories"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Shop Categories",
            "subtitle": "Group products on the HOCET Shop home page.",
        }
        return context


class ShopCategoryCreateView(StaffRequiredMixin, CreateView):
    model = ShopCategory
    form_class = ShopCategoryForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "New Shop Category"}
        context["form_heading"] = "New Shop Category"
        context["cancel_url"] = reverse("dashboard:shop_category_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Shop category has been created.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:shop_category_list")


class ShopCategoryUpdateView(StaffRequiredMixin, UpdateView):
    model = ShopCategory
    form_class = ShopCategoryForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": f"Edit Category: {self.object.name}"}
        context["form_heading"] = f"Edit Category: {self.object.name}"
        context["cancel_url"] = reverse("dashboard:shop_category_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Shop category has been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:shop_category_list")


class ShopCategoryDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = ShopCategory
    template_name = "dashboard/confirm_delete.html"
    success_message = "Shop category has been deleted."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Shop Category"}
        context["cancel_url"] = reverse("dashboard:shop_category_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:shop_category_list")


class TeamManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = StaffMember
    template_name = "dashboard/team_list.html"
    context_object_name = "members"
    search_fields = ("full_name", "role", "bio")

    def _current_group(self):
        requested = self.request.GET.get("group", "")
        allowed = {key for key, _label in TEAM_GROUPS}
        return requested if requested in allowed else TEAM_GROUPS[0][0]

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(group=self._current_group())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current = self._current_group()
        context["page"] = PAGES["team-manage"]
        context["current_group"] = current
        context["group_label"] = dict(TEAM_GROUPS)[current]
        context["teams"] = [
            {
                "key": key,
                "label": label,
                "count": StaffMember.objects.filter(group=key).count(),
            }
            for key, label in TEAM_GROUPS
        ]
        return context


TEAM_SOCIALS = [
    ("has_facebook", "facebook", "Facebook", "ph-facebook-logo"),
    ("has_instagram", "instagram", "Instagram", "ph-instagram-logo"),
    ("has_linkedin", "linkedin", "LinkedIn", "ph-linkedin-logo"),
]


def _team_social_fields(form):
    return [
        {
            "checkbox": form[checkbox],
            "url": form[url_field],
            "label": label,
            "icon": icon,
        }
        for checkbox, url_field, label, icon in TEAM_SOCIALS
    ]


def _team_list_url(group):
    return f"{reverse('dashboard:team_list')}?group={group}"


class TeamCreateView(StaffRequiredMixin, CreateView):
    model = StaffMember
    form_class = TeamForm
    template_name = "dashboard/team_form.html"

    def _group(self):
        allowed = {key for key, _label in TEAM_GROUPS}
        requested = self.request.GET.get("group", "")
        return requested if requested in allowed else TEAM_GROUPS[0][0]

    def get_initial(self):
        initial = super().get_initial()
        initial["group"] = self._group()
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["team-create"]
        context["form_heading"] = UI["add_team_member"]
        context["group_label"] = dict(TEAM_GROUPS)[self._group()]
        context["cancel_url"] = _team_list_url(self._group())
        context["social_fields"] = _team_social_fields(context["form"])
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["team_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return _team_list_url(self.object.group)


class TeamUpdateView(StaffRequiredMixin, UpdateView):
    model = StaffMember
    form_class = TeamForm
    template_name = "dashboard/team_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["team-edit"]
        context["form_heading"] = UI["edit_team_member"]
        context["group_label"] = dict(TEAM_GROUPS).get(self.object.group, "Team")
        context["cancel_url"] = _team_list_url(self.object.group)
        context["social_fields"] = _team_social_fields(context["form"])
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["team_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return _team_list_url(self.object.group)


class TeamDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = StaffMember
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["team_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["team-manage"]
        context["cancel_url"] = _team_list_url(self.object.group)
        return context

    def get_success_url(self):
        return _team_list_url(self.object.group)


class ChildManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Child
    template_name = "dashboard/child_list.html"
    context_object_name = "children"
    search_fields = ("full_name", "name", "story", "story_en")

    def get_queryset(self):
        queryset = super().get_queryset()
        active = self.request.GET.get("active")
        if active in ("1", "0"):
            queryset = queryset.filter(is_active=active == "1")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["children-manage"]
        return context


class ChildCreateView(StaffRequiredMixin, CreateView):
    model = Child
    form_class = ChildForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["children-create"]
        context["form_heading"] = UI["add_child"]
        context["cancel_url"] = reverse("dashboard:child_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["child_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:child_list")


class ChildUpdateView(StaffRequiredMixin, UpdateView):
    model = Child
    form_class = ChildForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["children-edit"]
        context["form_heading"] = UI["edit_child"]
        context["cancel_url"] = reverse("dashboard:child_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, str(UI["child_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:child_list")


class ChildDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Child
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["child_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["children-manage"]
        context["cancel_url"] = reverse("dashboard:child_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:child_list")


class HeroManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = HeroSlide
    search_fields = ("title", "alt_text", "alt_text_en")
    template_name = "dashboard/hero_list.html"
    context_object_name = "slides"

    def get_queryset(self):
        queryset = super().get_queryset()
        active = self.request.GET.get("active")
        if active in ("1", "0"):
            queryset = queryset.filter(is_active=active == "1")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["hero-manage"]
        return context


class HeroCreateView(StaffRequiredMixin, CreateView):
    model = HeroSlide
    form_class = HeroSlideForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["hero-create"]
        context["form_heading"] = UI["add_hero"]
        context["cancel_url"] = reverse("dashboard:hero_list")
        return context

    def form_valid(self, form):
        if "image" in form.changed_data and form.instance.image:
            form.instance.image = compress_image_file(
                form.instance.image, max_kb=200, allow_download=False, prefer_webp=True
            )
        messages.success(self.request, str(UI["hero_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:hero_list")


class HeroUpdateView(StaffRequiredMixin, UpdateView):
    model = HeroSlide
    form_class = HeroSlideForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["hero-edit"]
        context["form_heading"] = UI["edit_hero"]
        context["cancel_url"] = reverse("dashboard:hero_list")
        return context

    def form_valid(self, form):
        if "image" in form.changed_data and form.instance.image:
            form.instance.image = compress_image_file(
                form.instance.image, max_kb=200, allow_download=False, prefer_webp=True
            )
        messages.success(self.request, str(UI["hero_saved"]))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:hero_list")


class HeroDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = HeroSlide
    template_name = "dashboard/confirm_delete.html"
    success_message = UI["hero_deleted"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["hero-manage"]
        context["cancel_url"] = reverse("dashboard:hero_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:hero_list")


class OrderManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Order
    template_name = "dashboard/order_list.html"
    context_object_name = "orders"
    search_fields = ("full_name", "phone", "product__title", "delivery_notes")

    def get_queryset(self):
        queryset = super().get_queryset().select_related("product")
        fulfilled = self.request.GET.get("fulfilled")
        if fulfilled in ("1", "0"):
            queryset = queryset.filter(is_fulfilled=fulfilled == "1")
        payment_status = self.request.GET.get("payment_status")
        if payment_status in dict(Order.PaymentStatus.choices):
            queryset = queryset.filter(payment_status=payment_status)
        if self.request.GET.get("needs_confirmation") == "1":
            queryset = queryset.filter(
                payment_method=Order.PaymentMethod.CARD,
                payment_status__in=[
                    Order.PaymentStatus.PENDING,
                    Order.PaymentStatus.PENDING_CONFIRMATION,
                ],
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["orders-manage"]
        context["payment_statuses"] = Order.PaymentStatus.choices
        context["fulfillment_statuses"] = Order.FulfillmentStatus.choices
        context["selected_payment_status"] = self.request.GET.get("payment_status", "")
        context["selected_needs_confirmation"] = (
            self.request.GET.get("needs_confirmation") == "1"
        )
        context["pending_confirmation_count"] = Order.objects.filter(
            payment_method=Order.PaymentMethod.CARD,
            payment_status__in=[
                Order.PaymentStatus.PENDING,
                Order.PaymentStatus.PENDING_CONFIRMATION,
            ],
        ).count()
        context["manual_payment_form"] = ManualPaymentForm()
        return context


class OrderDetailView(StaffRequiredMixin, DetailView):
    model = Order
    template_name = "dashboard/order_detail.html"
    context_object_name = "order"

    def get_queryset(self):
        return super().get_queryset().select_related("product").prefetch_related("transactions")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["orders-manage"]
        context["fulfillment_statuses"] = Order.FulfillmentStatus.choices
        context["delivery_form"] = OrderDeliveryForm(instance=self.object)
        context["manual_payment_form"] = ManualPaymentForm()
        return context


def send_order_confirmation(order):
    """Notify the customer by SMS and record whether it was delivered."""
    if order.is_manual_payment:
        detail = order.delivery_notes or f"{order.total_price:,} TZS"
        message = (
            f"Hello {order.full_name}, we have received your manual payment of "
            f"{order.total_price:,} TZS ({detail}). Thank you for supporting HOCET."
        )
    else:
        message = (
            f"Hello {order.full_name}, your order of {order.product.title} "
            f"({order.quantity_display}) has been confirmed. Thank you for supporting HOCET."
        )
    sent = send_sms(order.phone, message)
    if sent:
        order.notified_at = timezone.now()
        order.save(update_fields=["notified_at", "updated_at"])
    return sent


class OrderConfirmView(StaffRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        if not order.is_fulfilled:
            order.is_fulfilled = True
            order.fulfillment_status = Order.FulfillmentStatus.PROCESSING
            order.save(update_fields=["is_fulfilled", "fulfillment_status", "updated_at"])

        if order.notified_at:
            messages.info(request, "Order confirmed. The customer was already notified.")
        elif send_order_confirmation(order):
            messages.success(request, "Order confirmed. The customer has been notified by SMS.")
        else:
            messages.warning(
                request,
                "Order confirmed, but the SMS was not sent. "
                "Set SMS_API_URL and SMS_API_TOKEN in the server environment and confirm again.",
            )
        return redirect("dashboard:order_detail", pk=order.pk)


class OrderToggleFulfilledView(StaffRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        order.is_fulfilled = not order.is_fulfilled
        order.fulfillment_status = (
            Order.FulfillmentStatus.PROCESSING
            if order.is_fulfilled
            else Order.FulfillmentStatus.PENDING
        )
        order.save(update_fields=["is_fulfilled", "fulfillment_status", "updated_at"])
        if order.is_fulfilled and not order.notified_at:
            if send_order_confirmation(order):
                messages.success(request, str(UI["order_updated"]) + " SMS sent to the customer.")
            else:
                messages.warning(
                    request,
                    str(UI["order_updated"])
                    + " SMS not sent - check the SMS gateway configuration.",
                )
        else:
            messages.success(request, str(UI["order_updated"]))
        return redirect("dashboard:order_list")


class OrderFulfillmentView(StaffRequiredMixin, View):
    allowed = {
        Order.FulfillmentStatus.PROCESSING,
        Order.FulfillmentStatus.DELIVERED,
    }

    def post(self, request, pk, status):
        order = get_object_or_404(Order, pk=pk)
        if status not in self.allowed:
            messages.error(request, "Unknown order status.")
            return redirect("dashboard:order_detail", pk=order.pk)
        if order.payment_status != Order.PaymentStatus.PAID:
            messages.error(request, "This order is not paid yet. Confirm the payment first.")
            return redirect("dashboard:order_detail", pk=order.pk)
        order.fulfillment_status = status
        order.is_fulfilled = True
        order.save(update_fields=["fulfillment_status", "is_fulfilled", "updated_at"])
        messages.success(request, f"Order {order.order_number} updated to {order.get_fulfillment_status_display()}.")
        return redirect("dashboard:order_detail", pk=order.pk)


class OrderDeliveryUpdateView(StaffRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        previous_status = order.delivery_status
        form = OrderDeliveryForm(request.POST, instance=order)
        if not form.is_valid():
            errors = " ".join(
                error
                for field_errors in form.errors.values()
                for error in field_errors
            )
            messages.error(request, errors or "Could not update the delivery details.")
            return redirect("dashboard:order_detail", pk=order.pk)

        order = form.save(commit=False)
        if order.delivery_status == Order.DeliveryStatus.DELIVERED:
            if not order.delivered_at:
                order.delivered_at = timezone.now()
        else:
            order.delivered_at = None
        order.save()

        if order.delivery_status == Order.DeliveryStatus.DELIVERED:
            order.fulfillment_status = Order.FulfillmentStatus.DELIVERED
            order.is_fulfilled = True
            order.save(update_fields=["fulfillment_status", "is_fulfilled", "updated_at"])
        elif order.delivery_status in (
            Order.DeliveryStatus.PROCESSING,
            Order.DeliveryStatus.READY_FOR_PICKUP,
            Order.DeliveryStatus.SHIPPED,
        ):
            order.fulfillment_status = Order.FulfillmentStatus.PROCESSING
            order.save(update_fields=["fulfillment_status", "updated_at"])

        messages.success(
            request,
            f"Delivery status updated to {order.get_delivery_status_display()}.",
        )
        if order.delivery_status != previous_status:
            sms_sent, email_sent = send_delivery_status_notification(order)
            if sms_sent:
                messages.info(request, "The customer has been notified by SMS.")
            else:
                messages.warning(request, "SMS was not sent. Please inform the customer manually.")
            if email_sent:
                messages.info(request, "A status email was sent to the customer.")
        return redirect("dashboard:order_detail", pk=order.pk)


class OrderMarkPaidView(StaffRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        if order.payment_method == Order.PaymentMethod.MOBILE_MONEY:
            messages.error(
                request,
                "Mobile money orders are confirmed automatically by the payment callback. "
                "Staff confirmation is only for card payments.",
            )
            return redirect("dashboard:order_detail", pk=order.pk)
        if order.payment_status == Order.PaymentStatus.PAID:
            messages.info(request, "This order is already marked as paid.")
            return redirect("dashboard:order_detail", pk=order.pk)
        transaction_id = (request.POST.get("transaction_id") or "").strip()
        order.payment_status = Order.PaymentStatus.PAID
        order.paid_at = timezone.now()
        order.azampay_transaction_id = transaction_id or order.azampay_transaction_id or "MANUAL"
        order.save(
            update_fields=[
                "payment_status",
                "paid_at",
                "azampay_transaction_id",
                "updated_at",
            ]
        )
        order.transactions.filter(external_id=order.order_number).update(status="manual-confirmed")
        sms_sent = order.sms_sent or send_order_confirmation_sms(order)
        email_sent = send_payment_confirmation_email(order)
        if sms_sent:
            messages.success(request, "Order confirmed. SMS sent to the customer.")
        else:
            messages.warning(
                request,
                "Order confirmed. SMS not sent. Please send the SMS manually.",
            )
        if email_sent:
            messages.info(request, "A confirmation email was sent to the customer.")
        return redirect("dashboard:order_detail", pk=order.pk)


class OrderSendSMSView(StaffRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        if order.payment_status != Order.PaymentStatus.PAID:
            messages.error(
                request, "Only paid orders can receive the confirmation SMS."
            )
        elif order.sms_sent:
            messages.info(request, "The SMS was already sent to this customer.")
        elif send_order_confirmation_sms(order):
            messages.success(request, "SMS sent to the customer.")
        else:
            messages.error(request, "SMS not sent. Please send the SMS manually.")
        if request.POST.get("next") == "list":
            return redirect("dashboard:order_list")
        return redirect("dashboard:order_detail", pk=order.pk)


class ManualPaymentManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = ManualPayment
    template_name = "dashboard/manual_payment_list.html"
    context_object_name = "payments"
    search_fields = ("name", "phone", "description", "payment_method")

    def get_queryset(self):
        return super().get_queryset().select_related("confirmed_by", "order")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Manual Payments",
            "subtitle": "Payments received outside online checkout, recorded and confirmed by staff.",
        }
        context["form"] = ManualPaymentForm()
        context["payment_methods"] = ManualPayment.PaymentMethod.choices
        context["total_amount"] = (
            self.get_queryset().aggregate(total=Sum("amount"))["total"] or 0
        )
        return context


class ManualPaymentCreateView(StaffRequiredMixin, CreateView):
    model = ManualPayment
    form_class = ManualPaymentForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Record Manual Payment",
            "subtitle": "Confirm a payment received by phone, bank or in person.",
        }
        context["form_heading"] = "Record Manual Payment"
        context["cancel_url"] = reverse("dashboard:manual_payment_list")
        return context

    def form_valid(self, form):
        payment = form.save(commit=False)
        payment.confirmed_by = self.request.user
        with transaction.atomic():
            payment.save()
            order = Order.objects.create(
                product=None,
                full_name=payment.name,
                phone=payment.phone,
                address="",
                preferred_date=None,
                quantity=1,
                unit_price=payment.amount,
                total_price=payment.amount,
                payment_method=Order.PaymentMethod.MANUAL,
                payment_status=Order.PaymentStatus.PAID,
                azampay_transaction_id=f"MANUAL-{payment.pk}",
                paid_at=timezone.now(),
                delivery_notes=payment.description,
            )
            payment.order = order
            payment.save(update_fields=["order"])
        messages.success(
            self.request,
            f"Manual payment of {payment.amount:,} TZS recorded and added to Manage Orders.",
        )
        if self.request.POST.get("next") == "order_list":
            return redirect("dashboard:order_list")
        return redirect("dashboard:manual_payment_list")

    def form_invalid(self, form):
        messages.error(self.request, "Please correct the errors below and try again.")
        return super().form_invalid(form)


class ManualPaymentDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = ManualPayment
    template_name = "dashboard/confirm_delete.html"
    success_message = "Manual payment moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": self.success_message}
        context["cancel_url"] = reverse("dashboard:manual_payment_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:manual_payment_list")


class CardPaymentManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = CardPayment
    search_fields = ("card_holder_name", "transaction_id", "last4")
    template_name = "dashboard/card_payment_list.html"
    context_object_name = "card_payments"

    def get_queryset(self):
        queryset = super().get_queryset().select_related("order", "donation")
        status = self.request.GET.get("status")
        if status in dict(CardPayment.Status.choices):
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            **PAGES["orders-manage"],
            "title": "Card Payments",
            "subtitle": "Card payments from the shop and donation forms.",
        }
        context["statuses"] = CardPayment.Status.choices
        context["selected_status"] = self.request.GET.get("status", "")
        return context


class CardPaymentConfirmView(StaffRequiredMixin, View):
    def post(self, request, pk):
        card_payment = get_object_or_404(CardPayment, pk=pk)
        if card_payment.status == CardPayment.Status.SUCCESS:
            messages.info(request, "This card payment is already confirmed.")
            return redirect("dashboard:card_payment_list")

        card_payment.status = CardPayment.Status.SUCCESS
        card_payment.transaction_id = (
            (request.POST.get("transaction_id") or "").strip()
            or card_payment.transaction_id
            or "MANUAL"
        )
        card_payment.save(update_fields=["status", "transaction_id"])

        order = card_payment.order
        if order and order.payment_status != Order.PaymentStatus.PAID:
            order.payment_status = Order.PaymentStatus.PAID
            order.paid_at = timezone.now()
            order.save(update_fields=["payment_status", "paid_at", "updated_at"])
            send_order_confirmation_sms(order)
            send_payment_confirmation_email(order)
        donation = card_payment.donation
        if donation and donation.status != DonationPledge.Status.CONFIRMED:
            donation.status = DonationPledge.Status.CONFIRMED
            donation.save(update_fields=["status", "updated_at"])

        messages.success(
            request, f"Card payment {card_payment.card_number} confirmed."
        )
        return redirect("dashboard:card_payment_list")


class RecurringDonationManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = RecurringDonation
    search_fields = ("donor_name", "donor_phone", "donation_code")
    template_name = "dashboard/recurring_donation_list.html"
    context_object_name = "recurring_donations"

    def get_queryset(self):
        queryset = super().get_queryset().select_related("child")
        status = self.request.GET.get("status")
        if status in dict(RecurringDonation.Status.choices):
            queryset = queryset.filter(status=status)
        donation_type = self.request.GET.get("donation_type")
        if donation_type in dict(RecurringDonation.DonationType.choices):
            queryset = queryset.filter(donation_type=donation_type)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            **PAGES["orders-manage"],
            "title": "Recurring Donations",
            "subtitle": "Monthly donors, their donation codes and payment status.",
        }
        context["statuses"] = RecurringDonation.Status.choices
        context["donation_types"] = RecurringDonation.DonationType.choices
        context["selected_status"] = self.request.GET.get("status", "")
        context["selected_donation_type"] = self.request.GET.get("donation_type", "")
        due = [
            donation
            for donation in RecurringDonation.objects.filter(
                status=RecurringDonation.Status.ACTIVE,
                next_payment_date__isnull=False,
            ).select_related("child")
            if donation.is_reminder_due
        ]
        context["reminder_due"] = due
        context["reminder_count"] = len(due)
        return context


class RecurringDonationReminderView(StaffRequiredMixin, View):
    def post(self, request, pk):
        recurring = get_object_or_404(RecurringDonation, pk=pk)
        sms_sent, email_sent = send_recurring_reminder(recurring)
        if sms_sent or email_sent:
            channels = []
            if sms_sent:
                channels.append("SMS")
            if email_sent:
                channels.append("email")
            messages.success(
                request,
                f"Reminder sent for {recurring.donation_code} via {', '.join(channels)}.",
            )
        else:
            messages.warning(
                request,
                "The reminder was not delivered. Check the SMS and email settings.",
            )
        return redirect("dashboard:recurring_donation_list")


class RecurringDonationActionView(StaffRequiredMixin, View):
    def post(self, request, pk):
        recurring = get_object_or_404(RecurringDonation, pk=pk)
        action = (request.POST.get("action") or "").strip()
        if action == "pause":
            if recurring.status == RecurringDonation.Status.ACTIVE:
                recurring.status = RecurringDonation.Status.PAUSED
                recurring.save(update_fields=["status"])
            messages.success(request, f"{recurring.donation_code} paused.")
        elif action == "resume":
            if recurring.status == RecurringDonation.Status.PAUSED:
                recurring.status = RecurringDonation.Status.ACTIVE
                recurring.save(update_fields=["status"])
            messages.success(request, f"{recurring.donation_code} resumed.")
        elif action == "cancel":
            recurring.status = RecurringDonation.Status.CANCELLED
            recurring.save(update_fields=["status"])
            messages.success(request, f"{recurring.donation_code} cancelled.")
        elif action == "record-payment":
            if recurring.status == RecurringDonation.Status.CANCELLED:
                messages.error(request, "This recurring donation is cancelled.")
            elif recurring.is_complete:
                messages.error(request, "This recurring donation has completed all its months.")
            else:
                recurring.record_payment(
                    transaction_id=(request.POST.get("transaction_id") or "").strip()
                )
                messages.success(
                    request,
                    f"Payment recorded for {recurring.donation_code}. "
                    f"Next payment: {recurring.next_payment_date:%d %b %Y}.",
                )
        else:
            messages.error(request, "Unknown recurring donation action.")
        return redirect("dashboard:recurring_donation_list")


class SponsorshipManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Sponsorship
    search_fields = ("sponsor_name", "donation_code", "child__full_name")
    template_name = "dashboard/sponsorship_list.html"
    context_object_name = "sponsorships"

    def get_queryset(self):
        queryset = super().get_queryset().select_related("child", "approved_by")
        status = self.request.GET.get("status")
        if status in dict(Sponsorship.Status.choices):
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            **PAGES["orders-manage"],
            "title": "Sponsorships",
            "subtitle": "Sponsorship requests and active sponsorships.",
        }
        context["statuses"] = Sponsorship.Status.choices
        context["selected_status"] = self.request.GET.get("status", "")
        context["pending_count"] = Sponsorship.objects.filter(
            status=Sponsorship.Status.PENDING_APPROVAL
        ).count()
        context["active_count"] = Sponsorship.objects.filter(
            status=Sponsorship.Status.ACTIVE
        ).count()
        return context


class SponsorshipActionView(StaffRequiredMixin, View):
    def post(self, request, pk):
        sponsorship = get_object_or_404(Sponsorship, pk=pk)
        action = (request.POST.get("action") or "").strip()
        if action == "approve":
            if sponsorship.status != Sponsorship.Status.PENDING_APPROVAL:
                messages.info(request, "This sponsorship request was already reviewed.")
            else:
                sponsorship.approve(request.user)
                emailed = send_sponsorship_approval_email(sponsorship)
                texted = send_sponsorship_approval_sms(sponsorship)
                channels = []
                if emailed:
                    channels.append("email")
                if texted:
                    channels.append("SMS")
                suffix = (
                    " The sponsor was notified by " + " and ".join(channels) + "."
                    if channels
                    else " The sponsor was not notified - check the email and SMS settings."
                )
                messages.success(request, f"{sponsorship.donation_code} approved." + suffix)
        elif action == "reject":
            sponsorship.status = Sponsorship.Status.CANCELLED
            sponsorship.save(update_fields=["status"])
            messages.success(request, f"{sponsorship.donation_code} rejected.")
        elif action == "pause":
            if sponsorship.status == Sponsorship.Status.ACTIVE:
                sponsorship.status = Sponsorship.Status.PAUSED
                sponsorship.save(update_fields=["status"])
            messages.success(request, f"{sponsorship.donation_code} paused.")
        elif action == "resume":
            if sponsorship.status == Sponsorship.Status.PAUSED:
                sponsorship.status = Sponsorship.Status.ACTIVE
                sponsorship.save(update_fields=["status"])
            messages.success(request, f"{sponsorship.donation_code} resumed.")
        elif action == "cancel":
            sponsorship.status = Sponsorship.Status.CANCELLED
            sponsorship.save(update_fields=["status"])
            messages.success(request, f"{sponsorship.donation_code} cancelled.")
        elif action == "record-payment":
            if sponsorship.status not in (
                Sponsorship.Status.ACTIVE,
                Sponsorship.Status.PAUSED,
            ):
                messages.error(request, "Only active or paused sponsorships can receive payments.")
            else:
                sponsorship.record_payment(
                    transaction_id=(request.POST.get("transaction_id") or "").strip()
                )
                messages.success(
                    request, f"Payment recorded for {sponsorship.donation_code}."
                )
        else:
            messages.error(request, "Unknown sponsorship action.")
        return redirect("dashboard:sponsorship_list")


class FullSponsorshipRequestManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = FullSponsorshipRequest
    template_name = "dashboard/full_sponsorship_list.html"
    context_object_name = "requests"
    search_fields = ("sponsor_name", "sponsor_phone", "sponsor_email", "child__full_name")

    def get_queryset(self):
        queryset = super().get_queryset().select_related("child", "approved_by")
        status = self.request.GET.get("status")
        if status in dict(FullSponsorshipRequest.Status.choices):
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            **PAGES["orders-manage"],
            "title": "Full Sponsorship Requests",
            "subtitle": "Guardian requests from the public Full Sponsorship page.",
        }
        context["statuses"] = FullSponsorshipRequest.Status.choices
        context["selected_status"] = self.request.GET.get("status", "")
        context["pending_count"] = FullSponsorshipRequest.objects.filter(
            status=FullSponsorshipRequest.Status.PENDING_APPROVAL
        ).count()
        return context


class FullSponsorshipRequestActionView(StaffRequiredMixin, View):
    def post(self, request, pk, action):
        full_request = get_object_or_404(FullSponsorshipRequest, pk=pk)
        if action == "approve":
            full_request.status = FullSponsorshipRequest.Status.ACTIVE
            full_request.approved_by = request.user
            full_request.approved_at = timezone.now()
            full_request.save(update_fields=["status", "approved_by", "approved_at"])
            sms_sent, email_sent = send_full_sponsorship_approval(full_request)
            messages.success(request, "Full Sponsorship request approved.")
            if sms_sent or email_sent:
                messages.info(request, "The guardian has been notified.")
            else:
                messages.warning(request, "Approved, but the guardian could not be notified. Please contact them manually.")
        elif action == "reject":
            full_request.status = FullSponsorshipRequest.Status.REJECTED
            full_request.save(update_fields=["status"])
            messages.success(request, "Full Sponsorship request rejected.")
        else:
            messages.error(request, "Unknown action.")
        return redirect("dashboard:full_sponsorship_list")


class ContactManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = ContactMessage
    template_name = "dashboard/contact_list.html"
    context_object_name = "contacts"
    search_fields = ("name", "email", "subject", "message")

    def get_queryset(self):
        queryset = super().get_queryset()
        read = self.request.GET.get("read")
        if read in ("1", "0"):
            queryset = queryset.filter(is_read=read == "1")
        if self.request.GET.get("starred") == "1":
            queryset = queryset.filter(is_starred=True)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["contacts-manage"]
        context["starred_only"] = self.request.GET.get("starred") == "1"
        return context


class ContactToggleReadView(StaffRequiredMixin, View):
    def post(self, request, pk):
        message = get_object_or_404(ContactMessage, pk=pk)
        message.is_read = not message.is_read
        message.save(update_fields=["is_read", "updated_at"])
        return redirect("dashboard:contact_list")


class ContactStarView(StaffRequiredMixin, View):
    def post(self, request, pk):
        message = get_object_or_404(ContactMessage, pk=pk)
        message.is_starred = not message.is_starred
        message.save(update_fields=["is_starred", "updated_at"])
        return redirect(request.POST.get("next") or "dashboard:contact_list")


class ContactMarkAllReadView(StaffRequiredMixin, View):
    def post(self, request):
        ContactMessage.objects.filter(is_read=False).update(is_read=True)
        messages.success(request, "All messages have been marked as read.")
        return redirect("dashboard:contact_list")


class ContactDetailView(StaffRequiredMixin, DetailView):
    model = ContactMessage
    template_name = "dashboard/contact_detail.html"
    context_object_name = "contact"

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        if not self.object.is_read:
            self.object.is_read = True
            self.object.save(update_fields=["is_read", "updated_at"])
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Message Details", "subtitle": "Full message from the sender"}
        labels = dict(ContactFormField.all_objects.values_list("key", "label"))
        context["extra_items"] = [
            (labels.get(key, key.replace("_", " ").title()), value)
            for key, value in (self.object.extra or {}).items()
            if value
        ]
        return context


class ContactDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = ContactMessage
    template_name = "dashboard/confirm_delete.html"
    success_message = "Message moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Message"}
        context["cancel_url"] = reverse("dashboard:contact_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:contact_list")


TRASH_MODELS = {
    "page": (CustomPage, "dashboard:page_list", "title"),
    "site_text": (SiteText, "dashboard:site_text_list", "key"),
    "chatbot_faq": (FAQ, "dashboard:chatbot_faq_list", "question"),
    "page_section": (PageExtraSection, "dashboard:page_section_list", "heading"),
    "page_visibility": (PageVisibility, "dashboard:page_visibility", "page_key"),
    "event_type": (EventType, "dashboard:event_list", "name_en"),
    "event": (EventAlbum, "dashboard:event_list", "title_en"),
    "event_photo": (EventPhoto, "dashboard:event_list", "title_en"),
    "hero": (HeroSlide, "dashboard:hero_list", "title"),
    "news": (Post, "dashboard:news_list", "title"),
    "project": (Project, "dashboard:project_list", "title"),
    "school_project": (SchoolProject, "dashboard:school_project_list", "name"),
    "product": (Product, "dashboard:product_list", "title"),
    "team": (StaffMember, "dashboard:team_list", "full_name"),
    "child": (Child, "dashboard:child_list", "full_name"),
    "order": (Order, "dashboard:order_list", "full_name"),
    "manual_payment": (ManualPayment, "dashboard:manual_payment_list", "name"),
    "message": (ContactMessage, "dashboard:contact_list", "subject"),
    "report": (Report, "dashboard:report_list", "title"),
    "impact": (ImpactStat, "dashboard:impact_list", "label"),
    "program": (Program, "dashboard:program_list", "title"),
    "video": (Video, "dashboard:video_list", "title"),
    "leader": (Leader, "dashboard:leader_list", "name"),
    "trustee": (Trustee, "dashboard:trustee_list", "name"),
    "legal_document": (LegalDocument, "dashboard:legal_document_list", "name"),
    "partner_inquiry": (PartnershipInquiry, "dashboard:partner_inquiry_list", "full_name"),
    "success_story": (SuccessStory, "dashboard:success_story_list", "title"),
    "volunteer": (VolunteerApplication, "dashboard:volunteer_list", "full_name"),
    "nav_item": (NavItem, "dashboard:navigation", "label"),
}


class TrashView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/trash.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = PAGES["trash"]
        items = []
        for key, (model, list_url, label_field) in TRASH_MODELS.items():
            for obj in model.all_objects.dead():
                items.append(
                    {
                        "model_key": key,
                        "pk": obj.pk,
                        "model_name": model._meta.verbose_name,
                        "label": getattr(obj, label_field, None) or str(obj),
                        "deleted_at": obj.deleted_at,
                        "list_url": reverse(list_url),
                    }
                )
        items.sort(key=lambda item: item["deleted_at"] or item["label"], reverse=True)
        context["items"] = items
        return context


class RestoreView(StaffRequiredMixin, View):
    def post(self, request, model_key, pk):
        entry = TRASH_MODELS.get(model_key)
        if entry is None:
            raise PermissionDenied
        model = entry[0]
        obj = get_object_or_404(model.all_objects, pk=pk, is_deleted=True)
        obj.restore()
        messages.success(request, str(t("Vipengele vimejeshwa vizuri.", "Item restored successfully.")))
        return redirect("dashboard:trash")


class ReportManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Report
    template_name = "dashboard/report_list.html"
    context_object_name = "reports"
    search_fields = ("title", "title_en", "summary")

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.GET.get("category")
        if category and category in dict(Report.Category.choices):
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Reports & Publications",
            "subtitle": "Annual, financial, project and governance documents.",
        }
        context["categories"] = Report.Category.choices
        return context


class ReportCreateView(StaffRequiredMixin, CreateView):
    model = Report
    form_class = ReportForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Report", "subtitle": "Upload an approved PDF document."}
        context["form_heading"] = "Add Report"
        context["cancel_url"] = reverse("dashboard:report_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:report_list")


class ReportUpdateView(StaffRequiredMixin, UpdateView):
    model = Report
    form_class = ReportForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Edit Report", "subtitle": "Update report details or replace the PDF."}
        context["form_heading"] = "Edit Report"
        context["cancel_url"] = reverse("dashboard:report_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:report_list")


class ReportDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Report
    template_name = "dashboard/confirm_delete.html"
    success_message = "Report moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Report"}
        context["cancel_url"] = reverse("dashboard:report_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:report_list")


class ImpactStatManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = ImpactStat
    search_fields = ("label", "label_en", "value")
    template_name = "dashboard/impact_list.html"
    context_object_name = "stats"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Our Impact Figures",
            "subtitle": "The numbers shown on the public Our Impact page.",
        }
        return context


class ImpactStatCreateView(StaffRequiredMixin, CreateView):
    model = ImpactStat
    form_class = ImpactStatForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Impact Figure", "subtitle": "Add a statistic for the public page."}
        context["form_heading"] = "Add Impact Figure"
        context["cancel_url"] = reverse("dashboard:impact_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:impact_list")


class ImpactStatUpdateView(StaffRequiredMixin, UpdateView):
    model = ImpactStat
    form_class = ImpactStatForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Edit Impact Figure", "subtitle": "Update the statistic and its description."}
        context["form_heading"] = "Edit Impact Figure"
        context["cancel_url"] = reverse("dashboard:impact_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:impact_list")


class ImpactStatDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = ImpactStat
    template_name = "dashboard/confirm_delete.html"
    success_message = "Impact figure moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Impact Figure"}
        context["cancel_url"] = reverse("dashboard:impact_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:impact_list")


class ProgramManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Program
    template_name = "dashboard/program_list.html"
    context_object_name = "programs"
    search_fields = ("title", "title_en", "subtitle")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Programs",
            "subtitle": "Objectives, beneficiaries, activities, achievements and images.",
        }
        return context


class ProgramCreateView(StaffRequiredMixin, CreateView):
    model = Program
    form_class = ProgramForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Program", "subtitle": "Create a new public program page."}
        context["form_heading"] = "Add Program"
        context["cancel_url"] = reverse("dashboard:program_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:program_list")


class ProgramUpdateView(StaffRequiredMixin, UpdateView):
    model = Program
    form_class = ProgramForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Edit Program", "subtitle": "Update all details shown on the program page."}
        context["form_heading"] = "Edit Program"
        context["cancel_url"] = reverse("dashboard:program_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:program_list")


class ProgramDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Program
    template_name = "dashboard/confirm_delete.html"
    success_message = "Program moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Program"}
        context["cancel_url"] = reverse("dashboard:program_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:program_list")


class PermanentDeleteView(StaffRequiredMixin, View):
    template_name = "dashboard/confirm_permanent_delete.html"

    def _entry(self, model_key):
        entry = TRASH_MODELS.get(model_key)
        if entry is None:
            raise PermissionDenied
        return entry

    def get(self, request, model_key, pk):
        model, list_url, label_field = self._entry(model_key)
        obj = get_object_or_404(model.all_objects, pk=pk, is_deleted=True)
        return render(
            request,
            self.template_name,
            {
                "page": {"title": "Delete Permanently"},
                "item": obj,
                "model_name": model._meta.verbose_name,
                "cancel_url": reverse("dashboard:trash"),
            },
        )

    def post(self, request, model_key, pk):
        model, list_url, label_field = self._entry(model_key)
        get_object_or_404(model.all_objects, pk=pk, is_deleted=True)
        model.all_objects.filter(pk=pk).hard_delete()
        messages.success(request, str(UI["item_deleted_permanently"]))
        return redirect("dashboard:trash")


class VideoManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = Video
    template_name = "dashboard/video_list.html"
    context_object_name = "videos"
    search_fields = ("title", "title_en", "description")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Video Gallery",
            "subtitle": "Add, edit or remove videos shown on the public Video Gallery page.",
        }
        context["nav_group"] = "videos"
        return context


class VideoCreateView(StaffRequiredMixin, CreateView):
    model = Video
    form_class = VideoForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Add Video", "subtitle": "Publish a new video."}
        context["form_heading"] = "Add Video"
        context["cancel_url"] = reverse("dashboard:video_list")
        context["nav_group"] = "videos"
        return context

    def get_success_url(self):
        messages.success(self.request, "Video added successfully.")
        return reverse("dashboard:video_list")


class VideoUpdateView(StaffRequiredMixin, UpdateView):
    model = Video
    form_class = VideoForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Edit Video", "subtitle": "Update the video details."}
        context["form_heading"] = "Edit Video"
        context["cancel_url"] = reverse("dashboard:video_list")
        context["nav_group"] = "videos"
        return context

    def get_success_url(self):
        messages.success(self.request, "Video updated successfully.")
        return reverse("dashboard:video_list")


class VideoDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = Video
    template_name = "dashboard/confirm_delete.html"
    success_message = "Video moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Video"}
        context["cancel_url"] = reverse("dashboard:video_list")
        context["nav_group"] = "videos"
        return context

    def get_success_url(self):
        return reverse("dashboard:video_list")


def _editor(page_key, label, description=""):
    return {
        "label": label,
        "url_name": "dashboard:page_edit",
        "kwargs": {"page_key": page_key},
        "description": description,
        "icon": "ph-pencil-simple",
    }


def _manager(label, url_name, description="", icon="ph-list"):
    return {
        "label": label,
        "url_name": url_name,
        "kwargs": {},
        "description": description,
        "icon": icon,
    }


MANAGE_SECTIONS = {
    "about": {
        "title": "Manage About Us",
        "subtitle": "History, mission, vision, core values, leadership, trustees and registration details.",
        "icon": "ph-info",
        "groups": [
            {
                "title": "Institutional Pages",
                "links": [
                    _editor("about", "About HOCET", "Main About page, introduction and highlights."),
                    _editor("about/historia", "Our History", "Story, milestones and timeline."),
                    _editor("about/dhamira-na-maono", "Mission & Vision", "Mission, vision and core values."),
                    _editor("about/who-we-are", "Who We Are", "Institutional identity and responsibility."),
                    _editor("about/leadership", "Our Leadership", "Leadership text and image."),
                    _editor("about/board", "Board of Trustees", "Governance and trustees text."),
                    _editor("about/legal", "Legal & Registration", "Registration copy and official records."),
                ],
            },
            {
                "title": "People & Governance",
                "links": [
                    _manager("Manage Leaders", "dashboard:leader_list", "Add, edit or remove profiles on the Leadership page.", "ph-users"),
                    _manager("Manage Trustees", "dashboard:trustee_list", "Add, edit or remove profiles on the Board of Trustees page.", "ph-shield"),
                    _manager("Team & Leadership", "dashboard:team_list", "People shown on leadership and staff pages.", "ph-users"),
                ],
            },
            {
                "title": "Shared Settings",
                "links": [
                    _manager("Core Values", "dashboard:homepage", "Edit the seven core values from the homepage editor.", "ph-heart"),
                    _manager("Legal Numbers", "dashboard:settings", "Trusteeship Ref 3140, TIN 104626890, School Reg S5068.", "ph-file-text"),
                ],
            },
        ],
        "stats": [
            {"label": "Editable pages", "model": CustomPage},
            {"label": "Team members", "model": StaffMember},
        ],
    },
    "school": {
        "title": "Manage School",
        "subtitle": "School overview, academics, teaching, student life, admissions and calendar.",
        "icon": "ph-graduation-cap",
        "groups": [
            {
                "title": "School Pages",
                "links": [
                    _editor("get-involved/our-school", "School Overview", "HOCET Secondary introduction and leaders."),
                    _editor("our-school/academic-programs", "Academic Programs", "Form One to Form Four programme."),
                    _editor("our-school/teaching-learning", "Teaching & Learning", "Teaching approach and culture."),
                    _editor("our-school/student-life", "Student Life", "Academic, social and personal development."),
                    _editor("our-school/admissions", "Admissions", "Admission information and requirements."),
                    _editor("our-school/calendar", "Academic Calendar", "Term dates and school activities."),
                ],
            },
            {
                "title": "School Content",
                "links": [
                    _manager("School Projects", "dashboard:school_project_list", "Student-run farming and livestock projects.", "ph-flag"),
                    _manager("Teachers & Staff", "dashboard:team_list", "Staff and teachers shown on school pages.", "ph-users"),
                ],
            },
        ],
        "stats": [{"label": "School projects", "model": SchoolProject}],
    },
    "programs": {
        "title": "Manage Programs",
        "subtitle": "Add, edit and remove programs with objectives, beneficiaries, activities, achievements and images.",
        "icon": "ph-tree-structure",
        "groups": [
            {
                "title": "Program Records",
                "links": [
                    _manager("All Programs", "dashboard:program_list", "Create, edit or delete any program.", "ph-tree-structure"),
                    _manager("Add Program", "dashboard:program_create", "Child Welfare, Education Support, Health, Outreach, Development.", "ph-plus"),
                    _editor("programs", "Programs Page", "Programs landing page copy."),
                    _editor("our-work", "Our Work Page", "Our Work introduction."),
                ],
            }
        ],
        "stats": [{"label": "Programs", "model": Program}],
    },
    "get-involved": {
        "title": "Manage Get Involved",
        "subtitle": "Donate, volunteer, partner, sponsor and fundraising content and payment details.",
        "icon": "ph-hands",
        "groups": [
            {
                "title": "Involvement Pages",
                "links": [
                    _editor("donate", "Donate", "Donation headings and introduction."),
                    _editor("get-involved/volunteer", "Volunteer", "Volunteer information."),
                    _editor("get-involved/partner", "Become a Partner", "Partnership information."),
                    _editor("get-involved/fundraising", "Fundraising", "Fundraising campaigns and copy."),
                    _editor("get-involved/sponsor-a-child", "Sponsor a Child", "Sponsorship story and introduction."),
                ],
            },
            {
                "title": "Related Content",
                "links": [
                    _manager("Payment Details", "dashboard:homepage", "Mobile money and card payment details.", "ph-wallet"),
                    _manager("Donation Projects", "dashboard:project_list", "Projects supporters can give to.", "ph-flag"),
                    _manager("Sponsored Children", "dashboard:child_list", "Children shown in sponsorship.", "ph-baby"),
                ],
            },
        ],
        "stats": [{"label": "Donation projects", "model": Project}],
    },
    "news": {
        "title": "Manage News & Events",
        "subtitle": "News, announcements, success stories, events, photos and videos.",
        "icon": "ph-newspaper",
        "groups": [
            {
                "title": "News & Updates",
                "links": [
                    _manager("Latest News", "dashboard:news_list", "Add, edit or delete news posts.", "ph-newspaper"),
                    _manager("Add News", "dashboard:news_create", "Publish a new article.", "ph-plus"),
                    _editor("news/announcements", "Announcements", "Official notices and updates."),
                    _editor("news/success-stories", "Success Stories", "Approved impact stories."),
                    _manager("Manage Success Stories", "dashboard:success_story_list", "Add, edit or delete stories and their before/after photos.", "ph-star"),
                ],
            },
            {
                "title": "Galleries",
                "links": [
                    _manager("Events & Photo Gallery", "dashboard:event_list", "Event categories, years and photo albums.", "ph-images"),
                    _manager("Video Gallery", "dashboard:video_list", "Add, edit or remove videos.", "ph-video-camera"),
                    _editor("news/photo-gallery", "Photo Gallery Page", "Photo gallery introduction."),
                    _editor("news/video-gallery", "Video Gallery Page", "Video gallery introduction."),
                ],
            },
        ],
        "stats": [
            {"label": "News posts", "model": Post},
            {"label": "Success stories", "model": SuccessStory},
            {"label": "Event albums", "model": EventAlbum},
            {"label": "Videos", "model": Video},
        ],
    },
    "impact": {
        "title": "Manage Impact",
        "subtitle": "Impact figures, descriptions and the impact areas shown on the public page.",
        "icon": "ph-chart-bar",
        "groups": [
            {
                "title": "Impact Figures",
                "links": [
                    _manager("All Figures", "dashboard:impact_list", "Children supported, students educated, projects completed.", "ph-chart-bar"),
                    _manager("Add Figure", "dashboard:impact_create", "Add a new statistic.", "ph-plus"),
                    _editor("impact", "Impact Page", "Page introduction and impact areas."),
                    _manager("Impact Text", "dashboard:homepage", "Edit impact area titles and descriptions.", "ph-pencil-simple"),
                ],
            }
        ],
        "stats": [{"label": "Impact figures", "model": ImpactStat}],
    },
    "transparency": {
        "title": "Manage Transparency",
        "subtitle": "Upload and remove PDF reports for annual, financial, project and governance records.",
        "icon": "ph-file-pdf",
        "groups": [
            {
                "title": "Documents",
                "links": [
                    _manager("All Reports", "dashboard:report_list", "Review every published document.", "ph-files"),
                    _manager("Upload Report", "dashboard:report_create", "Add an approved PDF document.", "ph-upload"),
                    _editor("transparency", "Transparency Page", "Page introduction and document categories."),
                ],
            }
        ],
        "stats": [{"label": "Reports", "model": Report}],
    },
    "child-protection": {
        "title": "Manage Child Protection",
        "subtitle": "Safeguarding policy, reporting procedures, contacts, privacy and terms.",
        "icon": "ph-shield-check",
        "groups": [
            {
                "title": "Policy Pages",
                "links": [
                    _editor("safeguarding", "Child Protection & Safeguarding", "All policy sections and contacts."),
                    _editor("about/legal", "Legal & Registration", "Official registration details."),
                    _manager("Upload Policy PDF", "dashboard:report_create", "Add a governance or policy document.", "ph-file-pdf"),
                ],
            }
        ],
        "stats": [{"label": "Governance documents", "model": Report}],
    },
    "contact": {
        "title": "Manage Contact",
        "subtitle": "Contact page details and messages submitted by visitors.",
        "icon": "ph-chats",
        "groups": [
            {
                "title": "Contact",
                "links": [
                    _manager("Messages", "dashboard:contact_list", "Read, filter and manage visitor messages.", "ph-envelope"),
                    _editor("contact", "Contact Page", "Address, phone, email and opening hours."),
                    _manager("Contact Text", "dashboard:homepage", "Edit contact labels and map embed.", "ph-pencil-simple"),
                ],
            }
        ],
        "stats": [{"label": "Unread messages", "model": ContactMessage}],
    },
    "footer": {
        "title": "Manage Footer",
        "subtitle": "Footer introduction, social media links and navigation labels.",
        "icon": "ph-layout",
        "groups": [
            {
                "title": "Sitewide Content",
                "links": [
                    _manager("Header & Footer Text", "dashboard:homepage", "Footer blurb, social links, tagline and menu labels.", "ph-pencil-simple"),
                    _manager("Navigation Manager", "dashboard:navigation", "Add, edit or reorder dropdown links.", "ph-list"),
                    _manager("Site Settings", "dashboard:settings", "Founder details and legal registration numbers.", "ph-gear"),
                    _manager("Hero Slides", "dashboard:hero_list", "Homepage banner images.", "ph-images"),
                ],
            }
        ],
        "stats": [{"label": "Navigation links", "model": NavItem}],
    },
    "chatbot": {
        "title": "Manage Chatbot FAQs",
        "subtitle": "Teach the HOCET AI assistant in Swahili and English so it rarely needs OpenAI.",
        "icon": "ph-robot",
        "groups": [
            {
                "title": "Local Knowledge Base",
                "links": [
                    _manager("All FAQs", "dashboard:chatbot_faq_list", "Add, edit or delete local questions and answers.", "ph-list"),
                    _manager("Add FAQ", "dashboard:chatbot_faq_create", "Teach the assistant a new answer.", "ph-plus"),
                ],
            }
        ],
        "stats": [{"label": "Chatbot FAQs", "model": FAQ}],
    },
}


class ManageSectionView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/manage_section.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        key = self.kwargs.get("section")
        section = MANAGE_SECTIONS.get(key)
        if section is None:
            raise Http404("Unknown dashboard section")

        groups = []
        for group in section["groups"]:
            links = []
            for link in group["links"]:
                href = reverse(link["url_name"], kwargs=link.get("kwargs") or {})
                links.append({**link, "href": href})
            groups.append({**group, "links": links})

        stats = []
        for stat in section.get("stats", []):
            queryset = stat["model"].objects.all()
            if stat["model"] is ContactMessage:
                queryset = queryset.filter(is_read=False)
            stats.append({"label": stat["label"], "value": queryset.count()})

        context["page"] = {"title": section["title"], "subtitle": section["subtitle"]}
        context["section"] = {**section, "groups": groups, "stats": stats, "key": key}
        context["nav_group"] = key
        context["section_keys"] = list(MANAGE_SECTIONS)
        return context


class SimpleListView(StaffRequiredMixin, SearchableMixin, ListView):
    template_name = "dashboard/simple_list.html"
    context_object_name = "items"
    list_title = ""
    list_subtitle = ""
    create_url_name = ""
    edit_url_name = ""
    delete_url_name = ""
    add_label = "Add New"
    search_fields = ()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": self.list_title, "subtitle": self.list_subtitle},
                "create_url": reverse(self.create_url_name),
                "edit_url_name": self.edit_url_name,
                "delete_url_name": self.delete_url_name,
                "add_label": self.add_label,
                "search_query": self.request.GET.get("q", ""),
            }
        )
        return context


class SimpleCreateView(StaffRequiredMixin, CreateView):
    template_name = "dashboard/form.html"
    list_url_name = ""
    heading = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": self.heading, "subtitle": ""},
                "form_heading": self.heading,
                "cancel_url": reverse(self.list_url_name),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, f"{self.heading} added successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(self.list_url_name)


class SimpleUpdateView(StaffRequiredMixin, UpdateView):
    template_name = "dashboard/form.html"
    list_url_name = ""
    heading = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": self.heading, "subtitle": ""},
                "form_heading": self.heading,
                "cancel_url": reverse(self.list_url_name),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, f"{self.heading} updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(self.list_url_name)


class SimpleDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    template_name = "dashboard/confirm_delete.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": self.success_message},
                "cancel_url": reverse(self.list_url_name),
            }
        )
        return context

    def get_success_url(self):
        return reverse(self.list_url_name)


class SiteTextManageView(StaffRequiredMixin, ListView):
    model = SiteText
    template_name = "dashboard/site_text_list.html"
    context_object_name = "items"
    paginate_by = 50

    def get_queryset(self):
        show_deleted = self.request.GET.get("trash") == "1"
        queryset = SiteText.all_objects.filter(is_deleted=show_deleted)
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(key__icontains=query)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "All website text",
            "subtitle": "Every label, heading and paragraph can be changed here. Changes appear on the website immediately.",
        }
        context["create_url"] = reverse("dashboard:site_text_create")
        context["edit_url_name"] = "dashboard:site_text_edit"
        context["delete_url_name"] = "dashboard:site_text_delete"
        context["add_label"] = "Add Text"
        context["show_deleted"] = self.request.GET.get("trash") == "1"
        context["restore_url_name"] = "dashboard:site_text_restore"
        return context


class SiteTextCreateView(StaffRequiredMixin, CreateView):
    model = SiteText
    form_class = SiteTextForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Add website text", "subtitle": ""},
                "form_heading": "Add website text",
                "cancel_url": reverse("dashboard:site_text_list"),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Website text added successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:site_text_list")


class SiteTextUpdateView(StaffRequiredMixin, UpdateView):
    model = SiteText
    form_class = SiteTextForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Edit website text", "subtitle": ""},
                "form_heading": "Edit website text",
                "cancel_url": reverse("dashboard:site_text_list"),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Website text updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:site_text_list")


class SiteTextDeleteView(StaffRequiredMixin, DeleteView):
    model = SiteText
    template_name = "dashboard/confirm_delete.html"

    def get_queryset(self):
        return SiteText.all_objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Delete website text"},
                "cancel_url": reverse("dashboard:site_text_list"),
            }
        )
        return context

    def form_valid(self, form):
        self.object.soft_delete()
        messages.success(self.request, "Website text moved to the trash.")
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse("dashboard:site_text_list")


class SiteTextRestoreView(StaffRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        item = get_object_or_404(SiteText.all_objects, pk=pk)
        item.restore()
        messages.success(request, "Website text restored.")
        return redirect("dashboard:site_text_list")


class ChatbotFaqManageView(StaffRequiredMixin, SearchableMixin, ListView):
    model = FAQ
    template_name = "dashboard/chatbot_faq_list.html"
    context_object_name = "faqs"
    search_fields = ("question", "answer")

    def get_queryset(self):
        queryset = super().get_queryset()
        language = self.request.GET.get("language")
        if language in dict(FAQ.Language.choices):
            queryset = queryset.filter(language=language)
        return queryset

    def get_paginate_by(self, queryset):
        return 20

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Manage Chatbot FAQs",
            "subtitle": "Answers the HOCET AI assistant uses before it calls OpenAI.",
        }
        context["languages"] = FAQ.Language.choices
        context["active_count"] = FAQ.objects.filter(is_active=True).count()
        context["learned_count"] = FAQ.objects.filter(source=FAQ.Source.OPENAI).count()
        return context


class ChatbotFaqCreateView(StaffRequiredMixin, CreateView):
    model = FAQ
    form_class = ChatbotFaqForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Add Chatbot FAQ",
            "subtitle": "Teach the assistant a question and its answer.",
        }
        context["form_heading"] = "Add Chatbot FAQ"
        context["cancel_url"] = reverse("dashboard:chatbot_faq_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Chatbot FAQ added successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:chatbot_faq_list")


class ChatbotFaqUpdateView(StaffRequiredMixin, UpdateView):
    model = FAQ
    form_class = ChatbotFaqForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Edit Chatbot FAQ",
            "subtitle": "Update the question, answer or language.",
        }
        context["form_heading"] = "Edit Chatbot FAQ"
        context["cancel_url"] = reverse("dashboard:chatbot_faq_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Chatbot FAQ updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:chatbot_faq_list")


class ChatbotFaqDeleteView(StaffRequiredMixin, SoftDeleteMixin, DeleteView):
    model = FAQ
    template_name = "dashboard/confirm_delete.html"
    success_message = "Chatbot FAQ moved to trash."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {"title": "Delete Chatbot FAQ"}
        context["cancel_url"] = reverse("dashboard:chatbot_faq_list")
        return context

    def get_success_url(self):
        return reverse("dashboard:chatbot_faq_list")


class ChatbotSettingsView(StaffRequiredMixin, UpdateView):
    model = ChatbotSettings
    form_class = ChatbotSettingsForm
    template_name = "dashboard/chatbot_settings.html"

    def get_object(self, queryset=None):
        return ChatbotSettings.load()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Chatbot Settings",
            "subtitle": "Change the HOCET instructions used by the AI assistant.",
        }
        context["recent_questions"] = ChatbotQuestion.objects.all()[:50]
        context["cancel_url"] = reverse("dashboard:chatbot_faq_list")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Chatbot settings have been saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:chatbot_settings")


class PageVisibilityManageView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/page_visibility.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        rows = {
            row.page_key: row for row in PageVisibility.all_objects.all()
        }
        entries = []
        for key, label, group in PUBLIC_PAGES:
            row = rows.get(key)
            entries.append(
                {
                    "key": key,
                    "label": label,
                    "group": group,
                    "is_deleted": bool(row and row.is_deleted),
                    "url": reverse(PAGE_URLS[key]) if key in PAGE_URLS else "",
                }
            )
        context["page"] = {
            "title": "Publish or remove pages",
            "subtitle": "Remove a built-in page from the website and restore it later from the trash.",
        }
        context["pages"] = entries
        return context


class PageVisibilityDeleteView(StaffRequiredMixin, View):
    def post(self, request, page_key, *args, **kwargs):
        row, _created = PageVisibility.all_objects.get_or_create(page_key=page_key)
        row.soft_delete()
        messages.success(request, f"{page_key} removed from the website.")
        return redirect("dashboard:page_visibility")


class PageVisibilityRestoreView(StaffRequiredMixin, View):
    def post(self, request, page_key, *args, **kwargs):
        row = get_object_or_404(PageVisibility.all_objects, page_key=page_key)
        row.restore()
        messages.success(request, f"{page_key} restored to the website.")
        return redirect("dashboard:page_visibility")


class PageExtraSectionManageView(StaffRequiredMixin, ListView):
    model = PageExtraSection
    template_name = "dashboard/page_extra_section_list.html"
    context_object_name = "items"
    paginate_by = 50

    def get_queryset(self):
        show_deleted = self.request.GET.get("trash") == "1"
        queryset = PageExtraSection.all_objects.filter(is_deleted=show_deleted)
        page_key = self.request.GET.get("page_key", "").strip()
        if page_key:
            queryset = queryset.filter(page_key=page_key)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page"] = {
            "title": "Extra page sections",
            "subtitle": "Add, edit, remove and restore sections on any built-in page.",
        }
        context["create_url"] = reverse("dashboard:page_section_create")
        context["edit_url_name"] = "dashboard:page_section_edit"
        context["delete_url_name"] = "dashboard:page_section_delete"
        context["restore_url_name"] = "dashboard:page_section_restore"
        context["add_label"] = "Add Section"
        context["show_deleted"] = self.request.GET.get("trash") == "1"
        context["page_choices"] = [(key, label) for key, label, _group in PUBLIC_PAGES]
        return context


class PageExtraSectionCreateView(StaffRequiredMixin, CreateView):
    model = PageExtraSection
    form_class = PageExtraSectionForm
    template_name = "dashboard/form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Add page section", "subtitle": ""},
                "form_heading": "Add page section",
                "cancel_url": reverse("dashboard:page_section_list"),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Page section added.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:page_section_list")


class PageExtraSectionUpdateView(StaffRequiredMixin, UpdateView):
    model = PageExtraSection
    form_class = PageExtraSectionForm
    template_name = "dashboard/form.html"

    def get_queryset(self):
        return PageExtraSection.all_objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Edit page section", "subtitle": ""},
                "form_heading": "Edit page section",
                "cancel_url": reverse("dashboard:page_section_list"),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Page section updated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("dashboard:page_section_list")


class PageExtraSectionDeleteView(StaffRequiredMixin, DeleteView):
    model = PageExtraSection
    template_name = "dashboard/confirm_delete.html"

    def get_queryset(self):
        return PageExtraSection.all_objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Remove page section"},
                "cancel_url": reverse("dashboard:page_section_list"),
            }
        )
        return context

    def form_valid(self, form):
        self.object.soft_delete()
        messages.success(self.request, "Page section moved to the trash.")
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse("dashboard:page_section_list")


class PageExtraSectionRestoreView(StaffRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        item = get_object_or_404(PageExtraSection.all_objects, pk=pk)
        item.restore()
        messages.success(request, "Page section restored.")
        return redirect("dashboard:page_section_list")


class LeaderManageView(SimpleListView):
    model = Leader
    list_title = "Leaders"
    list_subtitle = "Profiles shown on the Leadership & Governance page."
    create_url_name = "dashboard:leader_create"
    edit_url_name = "dashboard:leader_edit"
    delete_url_name = "dashboard:leader_delete"
    add_label = "Add Leader"
    search_fields = ("name", "role", "bio")


class LeaderCreateView(SimpleCreateView):
    model = Leader
    form_class = LeaderForm
    list_url_name = "dashboard:leader_list"
    heading = "Add Leader"


class LeaderUpdateView(SimpleUpdateView):
    model = Leader
    form_class = LeaderForm
    list_url_name = "dashboard:leader_list"
    heading = "Edit Leader"


class LeaderDeleteView(SimpleDeleteView):
    model = Leader
    list_url_name = "dashboard:leader_list"
    success_message = "Leader moved to trash."


class TrusteeManageView(SimpleListView):
    model = Trustee
    list_title = "Trustees"
    list_subtitle = "Profiles shown on the Board of Trustees page."
    create_url_name = "dashboard:trustee_create"
    edit_url_name = "dashboard:trustee_edit"
    delete_url_name = "dashboard:trustee_delete"
    add_label = "Add Trustee"
    search_fields = ("name", "role", "bio")


class TrusteeCreateView(SimpleCreateView):
    model = Trustee
    form_class = TrusteeForm
    list_url_name = "dashboard:trustee_list"
    heading = "Add Trustee"


class TrusteeUpdateView(SimpleUpdateView):
    model = Trustee
    form_class = TrusteeForm
    list_url_name = "dashboard:trustee_list"
    heading = "Edit Trustee"


class TrusteeDeleteView(SimpleDeleteView):
    model = Trustee
    list_url_name = "dashboard:trustee_list"
    success_message = "Trustee moved to trash."


class LegalDocumentManageView(SimpleListView):
    model = LegalDocument
    list_title = "Legal Documents"
    list_subtitle = "Official PDF documents shown on the Legal & Registration page."
    create_url_name = "dashboard:legal_document_create"
    edit_url_name = "dashboard:legal_document_edit"
    delete_url_name = "dashboard:legal_document_delete"
    add_label = "Upload Document"
    search_fields = ("name",)


class LegalDocumentCreateView(SimpleCreateView):
    model = LegalDocument
    form_class = LegalDocumentForm
    list_url_name = "dashboard:legal_document_list"
    heading = "Upload Legal Document"


class LegalDocumentUpdateView(SimpleUpdateView):
    model = LegalDocument
    form_class = LegalDocumentForm
    list_url_name = "dashboard:legal_document_list"
    heading = "Edit Legal Document"


class LegalDocumentDeleteView(SimpleDeleteView):
    model = LegalDocument
    list_url_name = "dashboard:legal_document_list"
    success_message = "Legal document moved to trash."


class SafeguardingPolicyUpdateView(SimpleUpdateView):
    model = SafeguardingPolicy
    form_class = SafeguardingPolicyForm
    list_url_name = "dashboard:settings"
    heading = "Edit Safeguarding Policy"

    def get_object(self, queryset=None):
        return SafeguardingPolicy.load()


class PartnershipInquiryManageView(SimpleListView):
    model = PartnershipInquiry
    list_title = "Partnership Inquiries"
    list_subtitle = "Enquiries submitted from the Become a Partner page."
    create_url_name = "dashboard:settings"
    edit_url_name = ""
    delete_url_name = "dashboard:partner_inquiry_delete"
    add_label = ""
    paginate_by = 20

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["create_url"] = ""
        return context


class PartnershipInquiryDeleteView(SimpleDeleteView):
    model = PartnershipInquiry
    list_url_name = "dashboard:partner_inquiry_list"
    success_message = "Inquiry moved to trash."


class SuccessStoryManageView(SimpleListView):
    model = SuccessStory
    list_title = "Success Stories"
    list_subtitle = "Stories shown on the Success Stories page."
    create_url_name = "dashboard:success_story_create"
    edit_url_name = "dashboard:success_story_edit"
    delete_url_name = "dashboard:success_story_delete"
    add_label = "Add Story"
    search_fields = ("title", "summary", "story", "content")


class SuccessStoryCreateView(SimpleCreateView):
    model = SuccessStory
    form_class = SuccessStoryForm
    list_url_name = "dashboard:success_story_list"
    heading = "Add Success Story"


class SuccessStoryUpdateView(SimpleUpdateView):
    model = SuccessStory
    form_class = SuccessStoryForm
    list_url_name = "dashboard:success_story_list"
    heading = "Edit Success Story"


class SuccessStoryDeleteView(SimpleDeleteView):
    model = SuccessStory
    list_url_name = "dashboard:success_story_list"
    success_message = "Success story moved to trash."


class SchoolMilestoneManageView(SimpleListView):
    model = SchoolMilestone
    list_title = "School Milestones"
    list_subtitle = "Timeline entries shown on the School History page."
    create_url_name = "dashboard:school_milestone_create"
    edit_url_name = "dashboard:school_milestone_edit"
    delete_url_name = "dashboard:school_milestone_delete"
    add_label = "Add Milestone"
    search_fields = ("year", "title", "description")


class SchoolMilestoneCreateView(SimpleCreateView):
    model = SchoolMilestone
    form_class = SchoolMilestoneForm
    list_url_name = "dashboard:school_milestone_list"
    heading = "Add School Milestone"


class SchoolMilestoneUpdateView(SimpleUpdateView):
    model = SchoolMilestone
    form_class = SchoolMilestoneForm
    list_url_name = "dashboard:school_milestone_list"
    heading = "Edit School Milestone"


class SchoolMilestoneDeleteView(SimpleDeleteView):
    model = SchoolMilestone
    list_url_name = "dashboard:school_milestone_list"
    success_message = "School milestone moved to trash."


class ProgramPageEditView(StaffRequiredMixin, UpdateView):
    template_name = "dashboard/form.html"
    page_title = "Programme Page"
    heading = "Edit Programme Page"
    success_text = "Programme page has been saved."

    def get_object(self, queryset=None):
        return self.model.load()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {
                    "title": self.page_title,
                    "subtitle": "Edit the content shown on the public page.",
                },
                "form_heading": self.heading,
                "cancel_url": reverse("dashboard:page_list"),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, self.success_text)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(self.url_name)


class ChildWelfarePageEditView(ProgramPageEditView):
    model = ChildWelfarePage
    form_class = ChildWelfarePageForm
    page_title = "Child Welfare and Care"
    heading = "Edit Child Welfare and Care"
    success_text = "Child Welfare page has been saved."
    url_name = "dashboard:child_welfare_edit"


class EducationSupportPageEditView(ProgramPageEditView):
    model = EducationSupportPage
    form_class = EducationSupportPageForm
    page_title = "Education Support"
    heading = "Edit Education Support"
    success_text = "Education Support page has been saved."
    url_name = "dashboard:education_support_edit"


class HealthNutritionPageEditView(ProgramPageEditView):
    model = HealthNutritionPage
    form_class = HealthNutritionPageForm
    page_title = "Health and Nutrition"
    heading = "Edit Health and Nutrition"
    success_text = "Health and Nutrition page has been saved."
    url_name = "dashboard:health_nutrition_edit"


class CommunityOutreachPageEditView(ProgramPageEditView):
    model = CommunityOutreachPage
    form_class = CommunityOutreachPageForm
    page_title = "Community Outreach"
    heading = "Edit Community Outreach"
    success_text = "Community Outreach page has been saved."
    url_name = "dashboard:community_outreach_edit"


class VolunteerApplicationManageView(SimpleListView):
    model = VolunteerApplication
    list_title = "Volunteer Applications"
    list_subtitle = "Applications submitted from the Community Outreach page."
    create_url_name = "dashboard:settings"
    edit_url_name = "dashboard:volunteer_detail"
    delete_url_name = "dashboard:volunteer_delete"
    add_label = ""
    search_fields = ("full_name", "email", "phone", "motivation")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["create_url"] = ""
        return context


class VolunteerApplicationDetailView(StaffRequiredMixin, DetailView):
    model = VolunteerApplication
    template_name = "dashboard/volunteer_detail.html"
    context_object_name = "application"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page": {"title": "Volunteer Application"},
                "cancel_url": reverse("dashboard:volunteer_list"),
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.is_read = True
        self.object.save(update_fields=["is_read", "updated_at"])
        messages.success(request, "Application marked as read.")
        return redirect("dashboard:volunteer_detail", pk=self.object.pk)


class VolunteerApplicationDeleteView(SimpleDeleteView):
    model = VolunteerApplication
    list_url_name = "dashboard:volunteer_list"
    success_message = "Volunteer application moved to trash."
