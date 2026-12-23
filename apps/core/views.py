import io
import os
import zipfile

from django.conf import settings
from django.contrib import messages
from django.contrib.staticfiles import finders
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from apps.children.models import Child
from apps.projects.forms import DonationPledgeForm
from apps.projects.models import DonationPledge, Project
from apps.shop import card_gateway
from apps.shop.forms import (
    CardDetailsForm,
    FullSponsorshipForm,
    RecurringDonationForm,
    SponsorshipForm,
)
from apps.shop.models import FullSponsorshipRequest, RecurringDonation, Sponsorship
from apps.shop.recurring import create_recurring_donation
from apps.shop.sponsorships import create_sponsorship
from apps.team.models import StaffMember

from .contact_email import send_contact_email
from .content import CORE_VALUES, PAGES, UI, t
from .event_catalog import (
    CURRENT_YEAR,
    START_YEAR,
    get_event,
    get_event_neighbors,
    get_event_search_data,
    get_event_type,
    get_event_types,
    get_events_for_type,
)
from .forms import ContactForm, PartnershipInquiryForm, VolunteerApplicationForm
from .models import (
    AboutPage,
    ChildWelfarePage,
    CommunityOutreachPage,
    CustomPage,
    EducationSupportPage,
    HealthNutritionPage,
    EventAlbum,
    HeroSlide,
    HomeSectionOrder,
    ImpactStat,
    Leader,
    LegalDocument,
    PartnershipInquiry,
    Program,
    PurposePage,
    Report,
    SafeguardingPolicy,
    SiteSettings,
    SuccessStory,
    Trustee,
    Video,
    VolunteerApplication,
)
from .page_editing import get_page
from .site_text import st
from .sponsorship import SPONSORSHIP, get_child


def _get_page(key):
    page = get_page(key)
    if page is None:
        raise Http404("Page not found")
    return page


def _paged(request, items, per_page=6):
    page_obj = Paginator(items, per_page).get_page(request.GET.get("page"))
    return page_obj.object_list, page_obj


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _process_contact(request, form, success_url):
    """Save and email a contact form, replying directly to the visitor."""
    if form.is_valid():
        saved = form.save()
        sent = send_contact_email(
            saved,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL],
            reply_to=[saved.email],
        )
        if sent:
            messages.success(request, str(UI["message_sent"]))
        else:
            messages.error(request, str(UI["message_send_failed"]))

        if _is_ajax(request):
            if sent:
                return JsonResponse({"ok": True, "message": str(UI["message_sent"])})
            return JsonResponse(
                {"ok": False, "error": str(UI["message_send_failed"])}, status=502
            )
        return redirect(success_url)

    if _is_ajax(request):
        return JsonResponse(
            {
                "ok": False,
                "error": str(UI["message_form_error"]),
                "errors": {
                    key: [str(item) for item in errors]
                    for key, errors in form.errors.items()
                },
            },
            status=400,
        )
    return None


def home(request):
    projects = Project.objects.filter(
        is_featured=True, status=Project.Status.ACTIVE
    ).order_by("order", "-created_at")[:3]

    if request.method == "POST":
        form = ContactForm(request.POST)
        response = _process_contact(request, form, "core:home")
        if response is not None:
            return response
    else:
        form = ContactForm()

    return render(
        request,
        "home.html",
        {
            "projects": projects,
            "form": form,
            "core_values": CORE_VALUES,
            "hero_slides": HeroSlide.objects.filter(is_active=True),
            "home_sections": {
                row.key: row for row in HomeSectionOrder.objects.all()
            },
            "home_sections_after": [
                row.key
                for row in HomeSectionOrder.objects.filter(
                    after_footer=True, is_visible=True
                )
            ],
            "home_sections_hidden": [
                row.key for row in HomeSectionOrder.objects.filter(is_visible=False)
            ],
        },
    )


def about_page(request):
    page = AboutPage.load()
    return render(
        request,
        "pages/about.html",
        {
            "page": page,
            "core_values": page.core_values.all(),
            "approaches": page.approaches.all(),
        },
    )


def content_page(request, page_key):
    context = {"page": _get_page(page_key), "page_key": page_key}
    if page_key == "get-involved/our-school":
        context["school_leaders"] = StaffMember.objects.filter(
            is_active=True,
            group=StaffMember.Group.SCHOOL_LEADERSHIP,
        )
        context["school_teachers"] = StaffMember.objects.filter(
            is_active=True,
            group=StaffMember.Group.TEACHER,
        )
    return render(
        request,
        "pages/content_page.html",
        context,
    )


def school_history(request):
    page = {
        "title": "School History",
        "eyebrow": "HOCET Secondary School",
        "subtitle": (
            "The story of HOCET Secondary School, from its founding in 2007 "
            "to the learning community it is today."
        ),
        "image": "img/news/sample-history.jpg",
        "image_alt": "HOCET Secondary School history",
        "parent": "About Us",
        "parent_url": "core:about",
    }
    timeline = [
        {
            "year": "2007",
            "title": "HOCET Secondary School is founded",
            "body": (
                "Historical institutional records identify 2007 as the year "
                "HOCET Secondary School was co-founded by HOCET and Kujali "
                "International, opening its doors to orphaned and vulnerable "
                "children in Shungubweni."
            ),
        },
        {
            "year": "2008",
            "title": "First classrooms and boarding",
            "body": (
                "The school grew from its first classrooms into a home away "
                "from home, providing accommodation, meals and care alongside "
                "secondary education."
            ),
        },
        {
            "year": "2012",
            "title": "Expanding the learning environment",
            "body": (
                "New facilities, teaching resources and school projects were "
                "introduced to give students practical skills and a safer place "
                "to learn."
            ),
        },
        {
            "year": "2016",
            "title": "NECTA examination centre",
            "body": (
                "The school was registered as a NECTA examination centre "
                "(centre number S5661), allowing its students to sit national "
                "examinations on campus."
            ),
        },
        {
            "year": "2020",
            "title": "Resilience through challenging seasons",
            "body": (
                "Staff and students adapted to difficult years with a focus on "
                "continuity of learning, student welfare and community support."
            ),
        },
        {
            "year": "2024",
            "title": "A growing school community",
            "body": (
                "Leadership, teachers and support staff now work together "
                "across academic programs, projects and student life."
            ),
        },
        {
            "year": "Today",
            "title": "Learning, care and opportunity",
            "body": (
                "HOCET Secondary School continues to combine education with "
                "care, guidance and opportunity for every child."
            ),
        },
    ]
    from apps.school.models import SchoolMilestone

    facts = [
        {"label": "Founded", "value": "2007"},
        {"label": "Registration", "value": SiteSettings.load().school_reg_number},
        {"label": "NECTA Centre", "value": SiteSettings.load().necta_centre_number},
        {"label": "Location", "value": "Shungubweni, Dar es Salaam"},
    ]
    milestones = list(SchoolMilestone.objects.filter(is_active=True))
    return render(
        request,
        "pages/school_history.html",
        {
            "page": page,
            "timeline": timeline,
            "milestones": milestones,
            "facts": facts,
        },
    )


def coming_soon(request):
    return render(
        request,
        "pages/coming_soon.html",
        {"page_title": request.GET.get("title", "Coming Soon")},
    )


def donate(request):
    projects = Project.objects.all()
    recurring_form = RecurringDonationForm(request.POST or None)
    if request.method == "POST" and request.POST.get("form_type") == "recurring":
        if recurring_form.is_valid():
            recurring = create_recurring_donation(recurring_form)
            request.session["recent_donation_code"] = recurring.donation_code
            messages.success(
                request,
                f"Recurring donation {recurring.donation_code} created. "
                "Keep this code to check, extend or cancel it.",
            )
            return redirect("core:donate")

    recent_code = request.session.pop("recent_donation_code", None)
    recent_donation = (
        RecurringDonation.objects.filter(donation_code=recent_code).first()
        if recent_code
        else None
    )
    return render(
        request,
        "pages/donate.html",
        {
            "page": _get_page("donate"),
            "projects": projects,
            "recurring_form": recurring_form,
            "recent_donation": recent_donation,
        },
    )


def sponsor_child(request):
    children, page_obj = _paged(request, SPONSORSHIP["children"], 6)
    child_options = [
        (item["slug"], f"{item['name']} ({item['short_name']})")
        for item in SPONSORSHIP["children"]
    ]
    sponsorship_form = SponsorshipForm(
        request.POST or None, child_options=child_options
    )
    if request.method == "POST" and request.POST.get("form_type") == "sponsorship":
        if sponsorship_form.is_valid():
            child_data = get_child(sponsorship_form.cleaned_data["child_slug"])
            child_obj, _created = Child.objects.get_or_create(
                slug=child_data["slug"],
                defaults={
                    "name": child_data["name"],
                    "full_name": child_data["name"],
                    "is_active": True,
                },
            )
            sponsorship = create_sponsorship(sponsorship_form, child_obj)
            request.session["recent_sponsorship_code"] = sponsorship.donation_code
            messages.success(
                request,
                "Your sponsorship request was received. "
                "It is waiting for approval from HOCET Head Office.",
            )
            return redirect("core:sponsor_child")

    recent_code = request.session.pop("recent_sponsorship_code", None)
    recent_sponsorship = (
        Sponsorship.objects.select_related("child")
        .filter(donation_code=recent_code)
        .first()
        if recent_code
        else None
    )
    return render(
        request,
        "pages/sponsor_a_child.html",
        {
            "page": _get_page("get-involved/sponsor-a-child"),
            "story": SPONSORSHIP,
            "children": children,
            "page_obj": page_obj,
            "total_children": len(SPONSORSHIP["children"]),
            "sponsorship_form": sponsorship_form,
            "recent_sponsorship": recent_sponsorship,
        },
    )


def sponsor_child_detail(request, child_slug):
    child = get_child(child_slug)
    if child is None:
        raise Http404("Child not found")

    other_children = [
        item for item in SPONSORSHIP["children"] if item["slug"] != child["slug"]
    ][:3]
    return render(
        request,
        "pages/sponsor_child_detail.html",
        {
            "page": _get_page("get-involved/sponsor-a-child"),
            "story": SPONSORSHIP,
            "child": child,
            "other_children": other_children,
        },
    )


def full_sponsorship(request, child_slug):
    child = get_child(child_slug)
    if child is None:
        raise Http404("Child not found")

    form = FullSponsorshipForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        full_request = form.save(commit=False)
        child_obj, _created = Child.objects.get_or_create(
            slug=child["slug"],
            defaults={
                "name": child["name"],
                "full_name": child["name"],
                "is_active": True,
            },
        )
        full_request.child = child_obj
        full_request.status = FullSponsorshipRequest.Status.PENDING_APPROVAL
        full_request.save()
        messages.success(
            request,
            "Your Full Sponsorship request has been received. "
            "Complete the payment below while our team reviews it.",
        )
        return redirect(
            f"{reverse('core:donation_form')}?amount={full_request.amount_per_month}"
            f"&child={child_slug}"
        )

    return render(
        request,
        "pages/full_sponsorship.html",
        {
            "page": {
                "title": f"Full Sponsorship for {child['name']}",
                "eyebrow": "Become a Guardian",
                "subtitle": (
                    "Stand with this child as a guardian and support their "
                    "education all the way to Form Six or college."
                ),
                "image": child["after_image"],
                "image_alt": child["after_alt"],
                "parent": "Sponsor a Child",
                "parent_url": "core:sponsor_child",
            },
            "child": child,
            "form": form,
            "story": SPONSORSHIP,
            "monthly_amount": 50000,
        },
    )


def donation_form(request):
    project = (
        Project.objects.filter(status=Project.Status.ACTIVE)
        .order_by("order", "-created_at")
        .first()
        or Project.objects.order_by("order", "-created_at").first()
    )
    child = get_child(request.POST.get("child_slug") or request.GET.get("child"))

    card_form = CardDetailsForm(request.POST or None)
    if request.method == "POST":
        form = DonationPledgeForm(request.POST)
        card_requested = (
            request.POST.get("payment_method") == DonationPledge.PaymentMethod.CARD
        )
        if form.is_valid() and (not card_requested or card_form.is_valid()):
            if project is None:
                messages.error(request, str(UI["donation_unavailable"]))
            else:
                pledge = form.save(commit=False)
                pledge.project = project
                if child:
                    pledge.child_slug = child["slug"]
                pledge.save()
                if card_requested:
                    _payment, paid, message = card_gateway.create_card_payment(
                        card_form, donation=pledge, amount=pledge.amount
                    )
                    if paid:
                        messages.success(request, message)
                    else:
                        messages.info(request, message)
                return redirect("projects:donation_thanks", reference=pledge.reference)
    else:
        try:
            amount = int(request.GET.get("amount", 50000))
        except (TypeError, ValueError):
            amount = 50000

        initial = {"amount": max(1000, amount)}
        if child:
            initial["is_recurring"] = True
            initial["recurring_interval"] = "monthly"
        form = DonationPledgeForm(initial=initial)

    display_project = None
    requested_project = request.GET.get("project")
    if requested_project:
        display_project = (
            Project.objects.filter(slug=requested_project).first() or project
        )

    page = dict(_get_page("donate"))
    page.update(
        {
            "title": t(st("donation_form.title", "Changia Sasa"), st("donation_form.title_en", "Donate Now")),
            "eyebrow": t(st("donation_form.eyebrow", "Mchango Salama"), st("donation_form.eyebrow_en", "Secure Giving")),
            "subtitle": t(
                st("donation_form.subtitle", "Mchango wako unasaidia elimu, chakula, afya na malezi ya watoto wa HOCET."),
                st("donation_form.subtitle_en", "Your gift supports education, food, health and care for HOCET children."),
            ),
            "image": "img/hero/hero-3.jpg",
            "image_alt": t("Watoto wa HOCET", "HOCET children"),
        }
    )

    return render(
        request,
        "pages/donation_form.html",
        {
            "page": page,
            "form": form,
            "card_form": card_form,
            "card_gateway_ready": card_gateway.is_configured(),
            "project": project,
            "display_project": display_project,
            "sponsor_child": child,
            "story": SPONSORSHIP,
        },
    )


def gallery_events(request):
    all_event_types = get_event_types()
    event_types, page_obj = _paged(request, all_event_types, 6)
    search_types, search_albums = get_event_search_data()
    return render(
        request,
        "pages/gallery_events.html",
        {
            "page": _get_page("gallery/matukio"),
            "event_types": event_types,
            "page_obj": page_obj,
            "total_event_types": len(all_event_types),
            "search_types": search_types,
            "search_albums": search_albums,
            "total_albums": sum(item["album_count"] for item in all_event_types),
            "start_year": START_YEAR,
            "current_year": CURRENT_YEAR,
        },
    )


def gallery_event_type(request, kind_slug):
    event_type = get_event_type(kind_slug)
    other_types = [
        item for item in get_event_types() if item["slug"] != event_type["slug"]
    ]
    events, page_obj = _paged(request, get_events_for_type(kind_slug), 8)
    return render(
        request,
        "pages/gallery_event_type.html",
        {
            "page": _get_page("gallery/matukio"),
            "event_type": event_type,
            "events": events,
            "page_obj": page_obj,
            "other_types": other_types,
        },
    )


def gallery_event_detail(request, kind_slug, year):
    event = dict(get_event(kind_slug, year))
    photos, page_obj = _paged(request, event.get("photos") or [], 12)
    event["photos"] = photos
    older_year, newer_year = get_event_neighbors(kind_slug, year)
    return render(
        request,
        "pages/gallery_event_detail.html",
        {
            "page": _get_page("gallery/matukio"),
            "event": event,
            "page_obj": page_obj,
            "event_type": get_event_type(kind_slug),
            "newer_year": newer_year,
            "older_year": older_year,
        },
    )


def gallery_event_zip(request, kind_slug, year):
    album = EventAlbum.objects.filter(event_type__slug=kind_slug, year=year).first()
    if album is None:
        raise Http404("Event not found")

    buffer = io.BytesIO()
    used_names = set()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, photo in enumerate(album.photos.filter(allow_download=True), start=1):
            name = str(photo.image) if photo.image else ""
            if not name or name.startswith(("http://", "https://")):
                continue
            path = finders.find(name) if name.startswith("img/") else os.path.join(settings.MEDIA_ROOT, name)
            if not path or not os.path.isfile(path):
                continue
            extension = os.path.splitext(name)[1].lower() or ".jpg"
            arcname = f"hocet-{kind_slug}-{year}-{index:02d}{extension}"
            if arcname in used_names:
                arcname = f"hocet-{kind_slug}-{year}-{photo.pk:02d}{extension}"
            used_names.add(arcname)
            archive.write(path, arcname)

    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = (
        f'attachment; filename="hocet-{kind_slug}-{year}-photos.zip"'
    )
    return response


def gallery_event_legacy(request, year):
    get_event("graduation", year)
    return redirect(
        "core:gallery_event_detail",
        kind_slug="graduation",
        year=year,
        permanent=True,
    )


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        response = _process_contact(request, form, "core:contact")
        if response is not None:
            return response
    else:
        form = ContactForm()

    return render(
        request,
        "pages/contact.html",
        {"page": _get_page("contact"), "form": form},
    )


def custom_page(request, slug):
    page = get_object_or_404(CustomPage, slug=slug, status=CustomPage.Status.PUBLISHED)
    return render(
        request,
        "pages/custom_page.html",
        {
            "custom_page": page,
            "page": {
                "title": page.title,
                "eyebrow": page.eyebrow,
                "subtitle": page.subtitle,
                "image": page.hero_url,
                "image_alt": page.hero_image_alt,
            },
        },
    )


def health_check(request):
    return JsonResponse({"status": "ok"})


def institutional_page(request, page_key):
    return render(
        request,
        "pages/institutional_page.html",
        {"page": _get_page(page_key)},
    )


def video_gallery(request):
    videos, page_obj = _paged(
        request, Video.objects.filter(is_active=True), 6
    )
    return render(
        request,
        "pages/video_gallery.html",
        {
            "page": _get_page("news/video-gallery"),
            "videos": videos,
            "page_obj": page_obj,
        },
    )


def transparency(request):
    reports = Report.objects.filter(is_published=True)
    category = request.GET.get("category", "")
    categories = Report.Category.choices
    if category and category in dict(categories):
        reports = reports.filter(category=category)
    reports, page_obj = _paged(request, reports, 6)
    return render(
        request,
        "pages/transparency.html",
        {
            "page": _get_page("transparency"),
            "reports": reports,
            "page_obj": page_obj,
            "categories": categories,
            "active_category": category,
        },
    )


def impact(request):
    return render(
        request,
        "pages/impact.html",
        {
            "page": _get_page("impact"),
            "stats": ImpactStat.objects.filter(is_active=True),
        },
    )


def work(request):
    programs, page_obj = _paged(request, Program.objects.filter(is_active=True), 6)
    return render(
        request,
        "pages/work.html",
        {
            "page": _get_page("our-work"),
            "programs": programs,
            "page_obj": page_obj,
        },
    )


def program_detail(request, slug):
    program = get_object_or_404(Program, slug=slug, is_active=True)
    return render(
        request,
        "pages/program_detail.html",
        {
            "page": {
                "title": program.display_title,
                "eyebrow": "Programs & Projects",
                "parent": "Our Work",
                "parent_url": "core:work",
                "subtitle": program.display_subtitle,
                "image": program.image_url,
                "image_alt": program.image_alt,
            },
            "program": program,
            "programs": Program.objects.filter(is_active=True).exclude(pk=program.pk),
        },
    )


def _public_page(key, title, subtitle, eyebrow=None):
    page = dict(_get_page(key))
    page["title"] = st(f"{key}.title", title)
    page["subtitle"] = st(f"{key}.subtitle", subtitle)
    if eyebrow:
        page["eyebrow"] = st(f"{key}.eyebrow", eyebrow)
    return page


def purpose_page(request):
    return render(request, "pages/purpose.html", {"page": PurposePage.load()})


def leadership_page(request):
    leaders, page_obj = _paged(request, Leader.objects.filter(is_active=True), 6)
    return render(
        request,
        "pages/leadership.html",
        {
            "page": _public_page(
                "about/leadership",
                "Leadership & Governance",
                "Leadership at HOCET is guided by integrity, responsible decision-making and transparency.",
                "About HOCET",
            ),
            "leaders": leaders,
            "page_obj": page_obj,
        },
    )


def board_page(request):
    trustees, page_obj = _paged(request, Trustee.objects.filter(is_active=True), 6)
    return render(
        request,
        "pages/board.html",
        {
            "page": _public_page(
                "about/board",
                "Board of Trustees",
                "The Board safeguards the purpose, values and long-term interests of HOCET.",
                "About HOCET",
            ),
            "trustees": trustees,
            "page_obj": page_obj,
        },
    )


def legal_page(request):
    documents, page_obj = _paged(
        request,
        LegalDocument.objects.filter(status=LegalDocument.Status.ACTIVE),
        6,
    )
    return render(
        request,
        "pages/legal.html",
        {
            "page": _public_page(
                "about/legal",
                "Legal & Registration",
                "Official institutional identity, registration records and documents.",
                "About HOCET",
            ),
            "documents": documents,
            "page_obj": page_obj,
            "site_settings": SiteSettings.load(),
        },
    )


def child_protection_page(request):
    return render(
        request,
        "pages/child_protection.html",
        {
            "page": _public_page(
                "safeguarding",
                "Child Protection & Safeguarding",
                "Promoting an environment where every child is respected, protected and supported.",
                "About HOCET",
            ),
            "policy": SafeguardingPolicy.load(),
        },
    )


IMPACT_STAT_LABELS = (
    "Children Supported",
    "Years of Service",
    "Education Initiatives",
    "Community Initiatives",
)


def impact_page(request):
    saved = list(ImpactStat.objects.filter(is_active=True).order_by("order", "pk")[:4])
    icons = ("users", "calendar", "graduation", "hands")
    stats = []
    for index, label in enumerate(IMPACT_STAT_LABELS):
        stat = saved[index] if index < len(saved) else None
        stats.append(
            {
                "display_label": st(f"impact.stat_{index + 1}", label),
                "value": stat.value if stat else "—",
                "display_description": stat.display_description if stat else "",
                "icon": stat.icon if stat else icons[index],
            }
        )
    return render(
        request,
        "pages/our_impact.html",
        {
            "page": _public_page(
                "impact",
                "Our Impact",
                "The difference care, education and opportunity make in the lives of children.",
                "About HOCET",
            ),
            "stats": stats,
        },
    )


def partner_page(request):
    if request.method == "POST":
        form = PartnershipInquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you for your inquiry. Our team will get in touch with you soon.",
            )
            return redirect("core:partner")
    else:
        form = PartnershipInquiryForm()
    return render(
        request,
        "pages/partner.html",
        {
            "page": _public_page(
                "get-involved/partner",
                "Become a Partner",
                "Work with HOCET to create opportunities for orphaned and vulnerable children.",
                "Get Involved",
            ),
            "form": form,
        },
    )


def success_stories_page(request):
    stories = SuccessStory.objects.filter(status=SuccessStory.Status.PUBLISHED)
    categories = SuccessStory.Category.choices
    category = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()
    if category and category in dict(categories):
        stories = stories.filter(category=category)
    if query:
        stories = stories.filter(
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(story__icontains=query)
            | Q(category__icontains=query)
        )
    featured = stories.filter(is_featured=True).first()
    remaining = stories.exclude(pk=featured.pk) if featured else stories
    remaining, page_obj = _paged(request, remaining, 6)
    return render(
        request,
        "pages/success_stories.html",
        {
            "page": _public_page(
                "news/success-stories",
                "Success Stories",
                "Stories of learning, growth and new opportunities.",
                "News & Events",
            ),
            "featured": featured,
            "stories": remaining,
            "page_obj": page_obj,
            "categories": categories,
            "active_category": category,
            "search_query": query,
        },
    )


def success_story_detail(request, pk):
    story = get_object_or_404(
        SuccessStory, pk=pk, status=SuccessStory.Status.PUBLISHED
    )
    return render(
        request,
        "pages/success_story_detail.html",
        {
            "page": {
                "title": story.title,
                "eyebrow": story.get_category_display(),
                "subtitle": story.excerpt,
                "image": story.image_url,
                "image_alt": story.title,
                "parent": "Success Stories",
                "parent_url": "core:success_stories",
            },
            "story": story,
        },
    )


def video_gallery_page(request):
    videos = Video.objects.filter(is_active=True, status=Video.Status.PUBLISHED)
    category = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()
    categories = Video.Category.choices
    if category and category in dict(categories):
        videos = videos.filter(category=category)
    if query:
        videos = videos.filter(Q(title__icontains=query) | Q(description__icontains=query))
    videos, page_obj = _paged(request, videos, 12)
    return render(
        request,
        "pages/videos.html",
        {
            "page": _public_page(
                "news/video-gallery",
                "Video Gallery",
                "Watch stories from across the HOCET community.",
                "News & Events",
            ),
            "videos": videos,
            "page_obj": page_obj,
            "categories": categories,
            "active_category": category,
            "search_query": query,
        },
    )


def child_welfare_page(request):
    return render(request, "programs/child_welfare.html", {"page": ChildWelfarePage.load()})


def education_support_page(request):
    return render(
        request, "programs/education.html", {"page": EducationSupportPage.load()}
    )


def health_nutrition_page(request):
    return render(request, "programs/health.html", {"page": HealthNutritionPage.load()})


def community_outreach_page(request):
    if request.method == "POST":
        form = VolunteerApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you for your interest. Our team will contact you soon.",
            )
            return redirect("core:program_community")
    else:
        form = VolunteerApplicationForm()
    return render(
        request,
        "programs/community.html",
        {
            "page": CommunityOutreachPage.load(),
            "form": form,
        },
    )
