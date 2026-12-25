import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.utils import timezone

from apps.children.models import Child
from apps.core.content import t
from apps.core.icons import ICON_CHOICES
from apps.core.home_content import (
    IMAGE_SEED,
    TEXT_SEED,
    VALUE_SEED,
    clear_cache,
)
from apps.core.models import (
    AboutApproach,
    AboutCoreValue,
    AboutPage,
    ChildWelfarePage,
    ChatbotSettings,
    CommunityOutreachPage,
    ContactFormField,
    ContactRecipient,
    CustomPage,
    CustomPageCta,
    CustomPageSection,
    EducationSupportPage,
    HealthNutritionPage,
    EventAlbum,
    EventPhoto,
    EventType,
    FAQ,
    HeroSlide,
    HomeImage,
    HomeText,
    HomeValue,
    ImpactStat,
    Leader,
    LegalDocument,
    NavColumn,
    NavDropdown,
    NavItem,
    NavLink,
    PageContentOverride,
    PageExtraSection,
    PageSectionOrder,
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
    TextAlign,
    Trustee,
    Video,
)
from apps.core.page_editing import (
    PUBLIC_PAGES,
    _alt_path,
    collect_fields,
    collect_sections,
    page_link_choices,
)
from apps.core.translate import translate_to_english
from apps.news.models import Post
from apps.projects.models import Project
from apps.school.models import SchoolMilestone, SchoolProject
from apps.shop.models import Order, Product, ShopCategory
from apps.team.models import StaffMember

from .models import ManualPayment


TEXT = "form-control"
SELECT = "form-select"
TEXTAREA = "form-control"
CHECKBOX = "form-check-input"
FILE = "form-control"
MANUAL_INPUT = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-ink placeholder:text-slate-400 focus:border-hocet focus:outline-none focus:ring-2 focus:ring-hocet/20"
MANUAL_SELECT = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-ink focus:border-hocet focus:outline-none focus:ring-2 focus:ring-hocet/20"
MANUAL_TEXTAREA = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-ink placeholder:text-slate-400 focus:border-hocet focus:outline-none focus:ring-2 focus:ring-hocet/20"

DEFAULT_IMAGE_SIZE_LIMIT = 500
IMAGE_SIZE_LIMITS = {
    "HeroSlideForm": 200,
    "TeamForm": 300,
}

FIELD_HELP = {
    "title": "Example: About Us or Our History",
    "name": "Example: Egg Chicken Project or Tomato Farming",
    "label": "Example: About HSS or School Projects",
    "slug": "Example: about-us",
    "eyebrow": "Example: Join Us or HOCET Secondary",
    "subtitle": "Write a short summary telling visitors what this page is about.",
    "body": "Write the full page content in English.",
    "summary": "Example: The poultry project gives students skills and income.",
    "description": "Describe in detail the purpose, activities and outcomes of this item.",
    "impact": "Explain how a purchase or donation helps HOCET children.",
    "full_name": "Example: Juma Abdallah",
    "first_name": "Example: Juma",
    "last_name": "Example: Abdallah",
    "phone": "Example: +255 700 000 000",
    "email": "Example: info@hocet.or.tz",
    "avatar": "Upload a small profile photo (up to 2MB).",
    "founder_name": "Example: Hezekia Mwalugaja",
    "founder_role": "Example: Founder and Director",
    "founder_photo": "Upload a photo of the founder (up to 2MB).",
    "image": "Upload a suitable photo (up to 2MB). Leave empty to keep the current photo.",
    "cover_image": "Upload a project photo (up to 2MB). Leave empty to keep the current photo.",
    "hero_image": "Upload a large page header image (up to 2MB).",
    "hero_image_alt": "Example: HOCET students learning in the garden",
    "photo": "Upload a suitable photo (up to 2MB).",
    "before_photo": "Upload a photo of the child before support (up to 2MB).",
    "after_photo": "Upload a photo of the child after support (up to 2MB).",
    "target_amount": "Example: 5000000 (target amount in TZS).",
    "raised_amount": "Example: 1250000 (amount raised in TZS).",
    "amount": "Example: 20000 (amount in TZS).",
    "status": "Choose the status shown on the project card: Active or Completed.",
    "is_active": "When enabled, this item appears on the website.",
    "is_featured": "When enabled, this project appears on the homepage.",
    "show_in_nav": "Tick this AND set Status to Published to show the page in the menu chosen below.",
    "menu": "Choose the dropdown menu that will display this link.",
    "page": "Choose an existing page (Pages). Leave empty to use Page/Link or a Custom URL.",
    "target": "Choose the website page this link opens.",
    "url": "Example: /get-involved/our-school/ or https://example.com",
    "order": "Example: 1 (lower numbers appear first).",
    "ordering": "Example: 1 (lower numbers appear first).",
    "assigned_forms": "Choose the class managing this project, or Form 1–4 for all students.",
    "product": "Choose a product sold in the shop that is related to this project.",
    "allowed_units": "Tick every unit this product can be sold in (for example Tray for eggs, Kg for meat, Piece for a pig). Enter a price for each ticked unit.",
    "unit_type": "The main unit shown first on the product page, for example Tray for eggs or Kg for meat.",
    "stock": "Example: 40 (quantity available in the shop).",
    "price_kilo": "Example: 1500 (price per kilo in TZS). Required when Kg is ticked.",
    "price_piece": "Example: 25000 (price per piece in TZS). Required when Piece is ticked.",
    "price_tray": "Example: 8500 (price per egg tray in TZS). Required when Tray is ticked.",
    "price_pack": "Example: 8000 (price per pack in TZS). Required when Pack is ticked.",
    "category": "Choose a product category: Farm Products, Livestock or Merchandise.",
    "name_en": "Example: Egg Chicken Project",
    "title_en": "Example: About Us",
    "summary_en": "Example: The egg project teaches students poultry management.",
    "description_en": "Write the English description matching the main text.",
    "impact_en": "Write the English impact statement matching the main text.",
    "alt_text": "Example: HOCET students learning",
    "alt_text_en": "Example: HOCET students learning",
    "year": "Example: 2026",
    "icon": "Choose a suitable icon for the card.",
    "nav_label": "Example: Our School (the label shown in the menu).",
    "nav_menu": "Choose the website dropdown that will display this page. Gallery pages appear in News & Events.",
    "kind": "Choose the content type: text or image.",
    "content": "Write the full article content in English.",
    "is_published": "When enabled, this article appears on the News page.",
    "group": "Choose a group: Headquarters, School Leadership, Teacher or Other.",
    "role": "Example: Science Teacher",
    "bio": "Write a short biography for this staff member.",
    "subject": "Example: Business or Agriculture",
    "since_year": "Example: 2015",
    "facebook": "Example: https://facebook.com/hocet",
    "linkedin": "Example: https://linkedin.com/company/hocet",
    "instagram": "Example: https://instagram.com/hocet",
    "age": "Example: 14",
    "class_level": "Example: Form 2",
    "school": "Example: HOCET Secondary School",
    "location": "Example: Hananasif, Kinondoni",
    "joined_year": "Example: 2020",
    "card_summary": "Example: She loves science and does well in class.",
    "quote": "Example: I want to become a doctor.",
    "dream": "Example: To become an engineer",
    "story": "Write the full story of this child.",
    "caption": "Example: Students farming at the school garden.",
    "caption_en": "Example: Students farming at the school garden.",
    "event_type": "Choose the event type that owns this album.",
    "card_image": "Upload the image shown on the event card (up to 2MB).",
    "document": "Upload a PDF document (up to 10MB).",
    "year": "Example: 2026 (year of the report).",
    "category": "Choose a report type: Annual, Financial, Project or Governance.",
    "value": "Example: 500+ (the value shown on the statistics card).",
    "objectives": "Write the programme objectives in English.",
    "beneficiaries": "Describe the people or groups who benefit from this programme.",
    "activities": "Describe the main activities carried out under this programme.",
    "achievements": "Describe the achievements so far.",
    "question": "Example: HOCET ilianzishwa lini? Write it as a visitor would ask it.",
    "answer": "Write a short, factual answer in the language selected below.",
    "language": "Choose Swahili for Kiswahili questions and English for Kiingereza questions.",
    "source": "Shows whether the answer was seeded, added by staff or learned from OpenAI.",
    "is_active": "When enabled, the chatbot may use this answer.",
}

FORM_FIELD_HELP = {
    "CustomPageForm": {
        "title": "Example: About Us or Our History",
        "slug": "Example: about-us",
    },
    "NavItemForm": {
        "label": "Example: About HSS or School Projects",
        "target": "Choose the HOCET page this link should open.",
    },
    "ProjectForm": {
        "title": "Example: Egg Chicken Project or Tomato Farming",
        "cover_image": "Upload the image shown on the project card (up to 2MB).",
    },
}


class HelpTextMixin:
    """Give every staff form field a short grey hint and a placeholder."""

    placeholder_widgets = (
        forms.TextInput,
        forms.Textarea,
        forms.NumberInput,
        forms.EmailInput,
        forms.URLInput,
        forms.DateInput,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        overrides = FORM_FIELD_HELP.get(type(self).__name__, {})
        image_limit = IMAGE_SIZE_LIMITS.get(type(self).__name__, DEFAULT_IMAGE_SIZE_LIMIT)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.ClearableFileInput):
                field.widget.attrs.setdefault("data-max-kb", str(image_limit))
            hint = overrides.get(name) or FIELD_HELP.get(name)
            if not hint:
                continue
            if not field.help_text:
                field.help_text = hint
            if (
                isinstance(field.widget, self.placeholder_widgets)
                and not field.widget.attrs.get("placeholder")
            ):
                field.widget.attrs["placeholder"] = hint



class LiveValidationMixin:
    """Adds data-* hints consumed by form-validation.js for inline validation."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.add_live_validation()

    def add_live_validation(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                continue
            attrs = widget.attrs
            attrs["data-live-validate"] = "true"

            if field.required and not isinstance(widget, forms.FileInput):
                attrs["data-required"] = "true"
                attrs["data-error-required"] = str(
                    t(
                        f"{field.label} linahitajika.",
                        f"{field.label} is required.",
                    )
                )

            if isinstance(field, forms.EmailField):
                attrs["data-type"] = "email"
                attrs["data-error-email"] = str(
                    t("Weka barua pepe halali.", "Enter a valid email address.")
                )

            if isinstance(widget, forms.FileInput):
                attrs["data-image-preview"] = "true"
                attrs["data-max-size"] = "2097152"
                attrs["accept"] = "image/*"
                attrs["data-error-file"] = str(
                    "Choose an image under 2MB."
                )

            min_value = getattr(field, "min_value", None)
            if min_value is not None:
                attrs["data-min"] = str(min_value)
                attrs["data-error-min"] = str(
                    t("Thamani ni ndogo sana.", "Value is too small.")
                )


class AutoTranslateMixin:
    """Fill blank ``*_en`` fields from the base fields staff enter.

    Staff write one language only. The English version is generated when the
    form is saved, so no second set of inputs is shown in the dashboard.
    """

    translate_fields = {}

    def save(self, commit=True):
        instance = super().save(commit=False)
        for source, target in self.translate_fields.items():
            value = getattr(instance, source, "") or ""
            current = getattr(instance, target, "") or ""
            if value.strip() and not str(current).strip():
                setattr(instance, target, translate_to_english(str(value)))
        if commit:
            instance.save()
            if hasattr(self, "save_m2m"):
                self.save_m2m()
        return instance


class StaffAuthenticationForm(HelpTextMixin, LiveValidationMixin, AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": TEXT,
                "placeholder": "your.username",
                "autocomplete": "username",
                "autocapitalize": "none",
            }
        ),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": TEXT,
                "placeholder": "â€¢â€¢â€¢â€¢â€¢â€¢â€¢â€¢",
                "autocomplete": "current-password",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["placeholder"] = "your.username"
        self.fields["password"].widget.attrs["placeholder"] = "Enter your password"
        for field in self.fields.values():
            attrs = field.widget.attrs
            if "data-error-required" in attrs:
                attrs["data-error-required"] = f"{field.label} is required."
            if "data-error-email" in attrs:
                attrs["data-error-email"] = "Enter a valid email address."
            if "data-error-file" in attrs:
                attrs["data-error-file"] = "Choose an image under 2MB."
            if "data-error-min" in attrs:
                attrs["data-error-min"] = "Value is too small."

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise ValidationError(
                "This account is not allowed to access the staff dashboard.",
                code="not_staff",
            )


class StaffProfileForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ["first_name", "last_name", "phone", "avatar"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": TEXT}),
            "last_name": forms.TextInput(attrs={"class": TEXT}),
            "phone": forms.TextInput(attrs={"class": TEXT}),
            "avatar": forms.ClearableFileInput(attrs={"class": FILE}),
        }


class StaffPasswordForm(HelpTextMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            attrs = field.widget.attrs
            attrs["class"] = TEXT
            attrs["data-live-validate"] = "true"
            if field.required:
                attrs["data-required"] = "true"
                attrs["data-error-required"] = f"{field.label} is required."


ABOUT_TEXTAREAS = (
    "subtitle",
    "story_lead",
    "milestone_2002_body",
    "milestone_2007_body",
    "who_about_body",
    "who_responsibility_body",
    "vision_body",
    "mission_body",
    "school_body",
    "cta_body",
)


class AboutPageForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = AboutPage
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field, forms.ImageField):
                css = FILE
            elif isinstance(field, forms.ChoiceField):
                css = SELECT
            else:
                css = TEXT
            field.widget.attrs.setdefault("class", css)
            if name in ABOUT_TEXTAREAS:
                field.widget = forms.Textarea(attrs={"class": TEXTAREA, "rows": 3})


class AboutCoreValueForm(forms.ModelForm):
    class Meta:
        model = AboutCoreValue
        fields = ("title", "body", "icon", "order")
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "body": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "icon": forms.TextInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


AboutCoreValueFormSet = forms.inlineformset_factory(
    AboutPage, AboutCoreValue, form=AboutCoreValueForm, extra=1, can_delete=True
)


class AboutApproachForm(forms.ModelForm):
    class Meta:
        model = AboutApproach
        fields = ("title", "body", "icon", "order")
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "body": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "icon": forms.TextInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


AboutApproachFormSet = forms.inlineformset_factory(
    AboutPage, AboutApproach, form=AboutApproachForm, extra=1, can_delete=True
)


class ColorWidget(forms.TextInput):
    template_name = "dashboard/widgets/color_input.html"


SITE_COLOR_FIELDS = (
    "primary_color",
    "secondary_color",
    "header_bg_color",
    "footer_bg_color",
    "text_color",
    "heading_color",
    "background_color",
)


DASHBOARD_FOOTER_FIELDS = (
    "dashboard_footer_copyright",
    "dashboard_footer_about_label",
    "dashboard_footer_about_url",
    "dashboard_footer_privacy_label",
    "dashboard_footer_privacy_url",
    "dashboard_footer_terms_label",
    "dashboard_footer_terms_url",
    "dashboard_footer_contact_label",
    "dashboard_footer_contact_url",
    "dashboard_footer_designed_by",
    "dashboard_footer_designed_by_url",
)

IMAGE_DOWNLOAD_FIELDS = (
    "download_hero",
    "download_news",
    "download_projects",
    "download_shop",
    "download_gallery",
    "download_team",
)


class SiteSettingsForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    COLOR_FIELDS = SITE_COLOR_FIELDS
    FOOTER_FIELDS = DASHBOARD_FOOTER_FIELDS
    IMAGE_DOWNLOAD_FIELDS = IMAGE_DOWNLOAD_FIELDS

    class Meta:
        model = SiteSettings
        fields = [
            "founder_name",
            "founder_role",
            "founder_photo",
            "institution_name",
            "trusteeship_ref",
            "tin",
            "school_name",
            "school_reg_number",
            "necta_centre_number",
            "logo",
            "favicon",
            "school_logo",
            "primary_color",
            "secondary_color",
            "header_bg_color",
            "footer_bg_color",
            "text_color",
            "heading_color",
            "background_color",
            "phone",
            "email",
            "address",
            "map_embed_url",
            "school_map_embed_url",
            "facebook_url",
            "instagram_url",
            "youtube_url",
            *IMAGE_DOWNLOAD_FIELDS,
        ] + list(DASHBOARD_FOOTER_FIELDS)
        widgets = {
            "founder_name": forms.TextInput(attrs={"class": TEXT}),
            "founder_role": forms.TextInput(attrs={"class": TEXT}),
            "founder_photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "institution_name": forms.TextInput(attrs={"class": TEXT}),
            "trusteeship_ref": forms.TextInput(attrs={"class": TEXT}),
            "tin": forms.TextInput(attrs={"class": TEXT}),
            "school_name": forms.TextInput(attrs={"class": TEXT}),
            "school_reg_number": forms.TextInput(attrs={"class": TEXT}),
            "necta_centre_number": forms.TextInput(attrs={"class": TEXT}),
            "logo": forms.ClearableFileInput(attrs={"class": FILE}),
            "favicon": forms.ClearableFileInput(attrs={"class": FILE}),
            "school_logo": forms.ClearableFileInput(attrs={"class": FILE}),
            "phone": forms.TextInput(attrs={"class": TEXT}),
            "email": forms.EmailInput(attrs={"class": TEXT}),
            "address": forms.Textarea(attrs={"class": TEXT, "rows": 3}),
            "map_embed_url": forms.TextInput(attrs={"class": TEXT}),
            "school_map_embed_url": forms.TextInput(attrs={"class": TEXT}),
            "facebook_url": forms.URLInput(attrs={"class": TEXT}),
            "instagram_url": forms.URLInput(attrs={"class": TEXT}),
            "youtube_url": forms.URLInput(attrs={"class": TEXT}),
            **{name: forms.TextInput(attrs={"class": TEXT}) for name in DASHBOARD_FOOTER_FIELDS},
            **{name: forms.CheckboxInput(attrs={"class": CHECKBOX}) for name in IMAGE_DOWNLOAD_FIELDS},
            **{name: ColorWidget() for name in SITE_COLOR_FIELDS},
        }

    def clean(self):
        cleaned_data = super().clean()

        for name in self.COLOR_FIELDS:
            value = (cleaned_data.get(name) or "").strip()
            if value and not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                self.add_error(name, "Enter a valid hex colour, for example #0580c7.")
        return cleaned_data


class NewsForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {"title": "title_en", "content": "content_en"}

    category = forms.ChoiceField(
        choices=Post.Category.choices,
        required=False,
        widget=forms.Select(attrs={"class": SELECT}),
    )
    publish_date = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(
            attrs={"class": TEXT, "type": "datetime-local"}
        ),
    )
    highlight_duration_days = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=365,
        initial=7,
        help_text="How many days the NEW badge stays visible.",
        widget=forms.NumberInput(attrs={"class": TEXT}),
    )

    def clean_category(self):
        return self.cleaned_data["category"] or Post.Category.NEWS

    def clean_publish_date(self):
        return self.cleaned_data["publish_date"] or timezone.now()

    def clean_highlight_duration_days(self):
        return self.cleaned_data.get("highlight_duration_days") or 7

    class Meta:
        model = Post
        fields = [
            "title",
            "slug",
            "category",
            "publish_date",
            "content",
            "text_align",
            "image",
            "is_published",
            "is_highlighted",
            "highlight_duration_days",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "content": forms.Textarea(attrs={"class": TEXTAREA, "rows": 9}),
            "text_align": forms.Select(attrs={"class": SELECT}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "is_published": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "is_highlighted": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


SOCIAL_FIELD_MAP = {
    "has_facebook": "facebook",
    "has_instagram": "instagram",
    "has_linkedin": "linkedin",
}


class TeamForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {"role": "role_en"}

    has_facebook = forms.BooleanField(required=False, label="Facebook")
    has_instagram = forms.BooleanField(required=False, label="Instagram")
    has_linkedin = forms.BooleanField(required=False, label="LinkedIn")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for checkbox, field_name in SOCIAL_FIELD_MAP.items():
            self.fields[checkbox].initial = bool(
                self.instance.pk and getattr(self.instance, field_name)
            )
            self.fields[checkbox].widget.attrs.update(
                {"class": "form-check-input social-toggle", "data-social": field_name}
            )

    def clean(self):
        cleaned_data = super().clean()
        for checkbox, field_name in SOCIAL_FIELD_MAP.items():
            if cleaned_data.get(checkbox):
                if not cleaned_data.get(field_name):
                    self.add_error(
                        field_name, "Please enter the link for this social media."
                    )
            else:
                cleaned_data[field_name] = ""
        return cleaned_data

    class Meta:
        model = StaffMember
        fields = [
            "group",
            "full_name",
            "role",
            "photo",
            "bio",
            "phone",
            "email",
            "facebook",
            "linkedin",
            "instagram",
            "subject",
            "since_year",
            "is_active",
            "order",
        ]
        labels = {"group": "Team"}
        widgets = {
            "group": forms.Select(attrs={"class": SELECT}),
            "full_name": forms.TextInput(attrs={"class": TEXT}),
            "role": forms.TextInput(attrs={"class": TEXT}),

            "photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "bio": forms.Textarea(attrs={"class": TEXTAREA, "rows": 5}),
            "phone": forms.TextInput(attrs={"class": TEXT}),
            "email": forms.EmailInput(attrs={"class": TEXT}),
            "facebook": forms.URLInput(attrs={"class": TEXT}),
            "linkedin": forms.URLInput(attrs={"class": TEXT}),
            "instagram": forms.URLInput(attrs={"class": TEXT}),
            "subject": forms.TextInput(attrs={"class": TEXT}),
            "since_year": forms.TextInput(attrs={"class": TEXT, "placeholder": "2015"}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class ProjectForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {
        "title": "title_en",
        "summary": "summary_en",
        "description": "description_en",
    }

    cover_image = forms.ImageField(
        label="Project Image",
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": FILE}),
        help_text="Upload the image shown on the project card (up to 2MB).",
    )

    class Meta:
        model = Project
        fields = [
            "title",
            "title_en",
            "slug",
            "summary",
            "summary_en",
            "description",
            "description_en",
            "text_align",
            "status",
            "target_amount",
            "raised_amount",
            "cover_image",
            "is_featured",
            "order",
        ]
        labels = {
            "title": "Project Name",
            "title_en": "Project Name (English)",
            "summary": "Short Description",
            "summary_en": "Short Description (English)",
            "description": "Full Description",
            "description_en": "Full Description (English)",
            "target_amount": "Target Amount (TZS)",
            "raised_amount": "Raised Amount (TZS)",
            "status": "Status (Active / Completed)",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "title_en": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "summary": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "summary_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 5}),
            "description_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 5}),
            "text_align": forms.Select(attrs={"class": SELECT}),
            "status": forms.Select(attrs={"class": SELECT}),
            "target_amount": forms.NumberInput(attrs={"class": TEXT, "min": 0}),
            "raised_amount": forms.NumberInput(attrs={"class": TEXT, "min": 0}),
            "is_featured": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }



class SchoolProjectForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {"name": "name_en", "description": "description_en"}

    class Meta:
        model = SchoolProject
        fields = [
            "name",
            "description",
            "purpose",
            "benefits",
            "economy",
            "student_impact",
            "image",
            "is_active",
            "assigned_forms",
            "product",
            "order",
        ]
        labels = {
            "is_active": "Status (checked = Active, unchecked = Suspended)",
            "purpose": "Why We Run This Project",
            "benefits": "How It Benefits Our Students",
            "economy": "Cost and Economy",
            "student_impact": "Student Impact",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4}),
            "purpose": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "benefits": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "economy": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "student_impact": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "assigned_forms": forms.Select(attrs={"class": SELECT}),
            "product": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class ProductForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {
        "title": "title_en",
        "summary": "summary_en",
        "description": "description_en",
        "impact": "impact_en",
    }

    price_kilo = forms.IntegerField(
        label=t("Bei kwa Kilo (TZS)", "Price per Kilo (TZS)"),
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={"class": TEXT}),
    )
    price_piece = forms.IntegerField(
        label=t("Bei kwa Kipande (TZS)", "Price per Piece (TZS)"),
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={"class": TEXT}),
    )
    price_tray = forms.IntegerField(
        label=t("Bei kwa Trei (TZS)", "Price per Tray (TZS)"),
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={"class": TEXT}),
    )
    price_pack = forms.IntegerField(
        label=t("Bei kwa Pact (TZS)", "Price per Pack (TZS)"),
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={"class": TEXT}),
    )

    class Meta:
        model = Product
        fields = [
            "title",
            "slug",
            "category",
            "shop_category",
            "summary",
            "description",
            "impact",
            "image",
            "unit_type",
            "allowed_units",
            "stock",
            "is_active",
            "order",
        ]
        widgets = {
            "allowed_units": forms.CheckboxSelectMultiple(
                attrs={"class": "form-check-input"}
            ),
            "unit_type": forms.Select(attrs={"class": SELECT}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "category": forms.Select(attrs={"class": SELECT}),
            "shop_category": forms.Select(attrs={"class": SELECT}),
            "summary": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 5}),
            "impact": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "stock": forms.NumberInput(attrs={"class": TEXT, "min": 0}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        prices = self.instance.effective_unit_prices if self.instance.pk else {}
        self.fields["price_kilo"].initial = prices.get("kilo", "")
        self.fields["price_piece"].initial = prices.get("piece", "")
        self.fields["price_tray"].initial = prices.get("tray", "")
        self.fields["price_pack"].initial = prices.get("pack", "")

    PRICE_FIELDS = {
        "kilo": "price_kilo",
        "piece": "price_piece",
        "tray": "price_tray",
        "pack": "price_pack",
    }

    def clean(self):
        cleaned_data = super().clean()
        allowed = cleaned_data.get("allowed_units") or []
        if not allowed:
            self.add_error(
                "allowed_units", "Choose at least one allowed unit for this product."
            )
            return cleaned_data
        existing = self.instance.effective_unit_prices if self.instance.pk else {}
        for unit in allowed:
            field = self.PRICE_FIELDS[unit]
            value = cleaned_data.get(field)
            if (value is None or value == "") and not existing.get(unit):
                self.add_error(
                    field,
                    f"Enter a price for {dict(Product.Unit.choices)[unit]}.",
                )
        return cleaned_data

    def save(self, commit=True):
        product = super().save(commit=False)
        existing = self.instance.effective_unit_prices if self.instance.pk else {}
        prices = {}
        for unit, field in self.PRICE_FIELDS.items():
            value = self.cleaned_data.get(field)
            if value is not None and value != "":
                prices[unit] = int(value)
            elif unit in existing:
                prices[unit] = existing[unit]
        allowed = self.cleaned_data.get("allowed_units") or []
        if allowed:
            product.allowed_units = allowed
            prices = {key: value for key, value in prices.items() if key in allowed}
        product.unit_prices = prices
        if commit:
            product.save()
        return product


class ShopCategoryForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = ShopCategory
        fields = ["name", "slug", "description", "icon", "image", "order", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "icon": forms.TextInput(attrs={"class": TEXT}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class OrderDeliveryForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "delivery_status",
            "delivery_notes",
            "expected_delivery_date",
            "tracking_number",
        ]
        widgets = {
            "delivery_status": forms.Select(attrs={"class": SELECT}),
            "delivery_notes": forms.Textarea(
                attrs={"class": TEXTAREA, "rows": 2, "placeholder": "Pickup at HOCET Secondary School, Shungubweni"}
            ),
            "expected_delivery_date": forms.DateInput(
                attrs={"class": TEXT, "type": "date"}
            ),
            "tracking_number": forms.TextInput(
                attrs={"class": TEXT, "placeholder": "Optional courier tracking number"}
            ),
        }


class ChildForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {"story": "story_en"}

    class Meta:
        model = Child
        fields = [
            "full_name",
            "name",
            "slug",
            "age",
            "class_level",
            "school",
            "location",
            "joined_year",
            "card_summary",
            "quote",
            "dream",
            "story",
            "needs",
            "amount_needed",
            "photo",
            "before_photo",
            "after_photo",
            "is_active",
            "order",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": TEXT}),
            "name": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "age": forms.NumberInput(attrs={"class": TEXT, "min": 0}),
            "class_level": forms.TextInput(attrs={"class": TEXT}),
            "school": forms.TextInput(attrs={"class": TEXT}),
            "location": forms.TextInput(attrs={"class": TEXT}),
            "joined_year": forms.TextInput(attrs={"class": TEXT}),
            "card_summary": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "quote": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "dream": forms.TextInput(attrs={"class": TEXT}),
            "story": forms.Textarea(attrs={"class": TEXTAREA, "rows": 8}),
            "needs": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4, "placeholder": "Education, food, health care, shelter..."}),
            "amount_needed": forms.NumberInput(attrs={"class": TEXT, "min": 0, "placeholder": "50000"}),
            "photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "before_photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "after_photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }

class HeroSlideForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {"alt_text": "alt_text_en"}

    class Meta:
        model = HeroSlide
        fields = ["title", "image", "alt_text", "is_active", "order"]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "alt_text": forms.TextInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class HomepageEditorForm(HelpTextMixin, LiveValidationMixin, forms.Form):
    """Single-language (English) editor for homepage text and images."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.text_objects = {obj.key: obj for obj in HomeText.objects.all()}
        self.image_objects = {obj.key: obj for obj in HomeImage.objects.all()}
        self.value_objects = {obj.pk: obj for obj in HomeValue.objects.all()}
        self.site = SiteSettings.load()

        for key, _section, label, sw, en, kind in TEXT_SEED:
            obj = self.text_objects.get(key)
            initial = (obj.value_en if obj and obj.value_en else en) or sw
            widget = (
                forms.Textarea(attrs={"class": TEXT, "rows": 3})
                if kind == "long"
                else forms.TextInput(attrs={"class": TEXT})
            )
            self.fields[f"text_{key}"] = forms.CharField(
                label=label,
                required=False,
                initial=initial,
                widget=widget,
                help_text=t(f"Example: Enter text for {label}."),
            )

        for key, _section, label, _default, alt_sw, alt_en in IMAGE_SEED:
            obj = self.image_objects.get(key)
            initial_alt = (obj.alt_en if obj and obj.alt_en else alt_en) or alt_sw
            self.fields[f"image_{key}"] = forms.ImageField(
                label=label,
                required=False,
                widget=forms.ClearableFileInput(attrs={"class": FILE}),
                help_text=t(f"Upload a suitable image for {label} (up to 2MB)."),
            )
            self.fields[f"image_alt_{key}"] = forms.CharField(
                label="Image alt text",
                required=False,
                initial=initial_alt,
                widget=forms.TextInput(attrs={"class": TEXT}),
                help_text=t("Example: HOCET students learning."),
            )

        for index, seed in enumerate(VALUE_SEED, start=1):
            obj = self.value_objects.get(index)
            for suffix in ("title", "body"):
                initial = (obj and getattr(obj, f"{suffix}_en")) or seed[suffix]
                widget = (
                    forms.Textarea(attrs={"class": TEXT, "rows": 2})
                    if suffix == "body"
                    else forms.TextInput(attrs={"class": TEXT})
                )
                self.fields[f"value_{suffix}_{index}"] = forms.CharField(
                    label=f"Value {index} - {suffix}",
                    required=False,
                    initial=initial,
                    widget=widget,
                )
            self.fields[f"value_icon_{index}"] = forms.ChoiceField(
                label=f"Value {index} - icon",
                choices=HomeValue.ICON_CHOICES,
                initial=obj.icon if obj else seed["icon"],
                widget=forms.Select(attrs={"class": SELECT}),
            )

        self.fields["founder_name"] = forms.CharField(
            label="Founder name",
            required=False,
            initial=self.site.founder_name,
            widget=forms.TextInput(attrs={"class": TEXT}),
        )
        self.fields["founder_role"] = forms.CharField(
            label="Founder role",
            required=False,
            initial=self.site.founder_role,
            widget=forms.TextInput(attrs={"class": TEXT}),
        )
        self.fields["founder_photo"] = forms.ImageField(
            label="Founder photo",
            required=False,
            widget=forms.ClearableFileInput(attrs={"class": FILE}),
        )
        self.add_live_validation()

    def save(self):
        data = self.cleaned_data

        for key, section, label, *_rest in TEXT_SEED:
            obj, _created = HomeText.objects.get_or_create(
                key=key, defaults={"section": section, "label": label}
            )
            value = (data.get(f"text_{key}") or "").strip()
            obj.value = value
            obj.value_en = value
            obj.save()

        for key, section, label, *_rest in IMAGE_SEED:
            obj, _created = HomeImage.objects.get_or_create(
                key=key, defaults={"section": section, "label": label}
            )
            alt = (data.get(f"image_alt_{key}") or "").strip()
            obj.alt = alt
            obj.alt_en = alt
            uploaded = data.get(f"image_{key}")
            if uploaded:
                obj.image = uploaded
            obj.save()

        for index, seed in enumerate(VALUE_SEED, start=1):
            obj, _created = HomeValue.objects.get_or_create(
                pk=index,
                defaults={
                    "icon": seed["icon"],
                    "title": seed["title"],
                    "body": seed["body"],
                    "order": index,
                },
            )
            for suffix in ("title", "body"):
                value = (data.get(f"value_{suffix}_{index}") or "").strip()
                setattr(obj, suffix, value)
                setattr(obj, f"{suffix}_en", value)
            obj.icon = data.get(f"value_icon_{index}") or seed["icon"]
            obj.save()

        self.site.founder_name = (data.get("founder_name") or "").strip()
        self.site.founder_role = (data.get("founder_role") or "").strip()
        photo = data.get("founder_photo")
        if photo:
            self.site.founder_photo = photo
        self.site.save()

        cache.delete("hocet_site_settings")
        clear_cache()


class CustomPageForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = CustomPage
        fields = [
            "title",
            "slug",
            "eyebrow",
            "subtitle",
            "hero_image",
            "hero_image_alt",
            "hero_style",
            "hero_background_color",
            "body",
            "text_align",
            "status",
            "show_in_nav",
            "nav_menu",
            "nav_label",
            "order",
        ]
        widgets = {
            "subtitle": forms.Textarea(attrs={"class": TEXT, "rows": 2}),
            "body": forms.Textarea(attrs={"class": TEXT, "rows": 10}),
            "text_align": forms.Select(attrs={"class": SELECT}),
            "hero_image": forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "1920x800"}
            ),
            "hero_style": forms.Select(attrs={"class": SELECT}),
            "hero_background_color": forms.TextInput(
                attrs={"class": TEXT, "type": "color"}
            ),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "eyebrow": forms.TextInput(attrs={"class": TEXT}),
            "hero_image_alt": forms.TextInput(attrs={"class": TEXT}),
            "nav_label": forms.TextInput(attrs={"class": TEXT}),
            "status": forms.Select(attrs={"class": SELECT}),
            "nav_menu": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class CustomPageSectionForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    _icon_widget = forms.Select(attrs={"class": SELECT, "data-icon-select": "true"})

    button_icon = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    button2_icon = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    card_button_icon_1 = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    card_button_icon_2 = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    card_button_icon_3 = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    card_button_icon_4 = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    card_button_icon_5 = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    card_button_icon_6 = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )

    class Meta:
        model = CustomPageSection
        fields = [
            "eyebrow",
            "title",
            "heading_side",
            "title_align",
            "title_color",
            "text_align",
            "layout",
            "image_style",
            "border_width",
            "collage_layout",
            "image",
            "collage_image_1",
            "collage_image_2",
            "collage_image_3",
            "collage_image_4",
            "image_alt",
            "body",
            "button_count",
            "button_style",
            "button_color",
            "button_label",
            "button_url",
            "button_icon",
            "button2_label",
            "button2_url",
            "button2_icon",
            "tiles_enabled",
            "tiles_text",
            "padding_top",
            "padding_bottom",
            "padding_left",
            "padding_right",
            "margin_top",
            "margin_bottom",
            "margin_left",
            "margin_right",
            "display_mode",
            "card_count",
            "card_design",
            "card_size",
            "card_button_enabled",
            "card_title_1",
            "card_body_1",
            "card_image_1",
            "card_button_label_1",
            "card_button_url_1",
            "card_button_icon_1",
            "card_title_2",
            "card_body_2",
            "card_image_2",
            "card_button_label_2",
            "card_button_url_2",
            "card_button_icon_2",
            "card_title_3",
            "card_body_3",
            "card_image_3",
            "card_button_label_3",
            "card_button_url_3",
            "card_button_icon_3",
            "card_title_4",
            "card_body_4",
            "card_image_4",
            "card_button_label_4",
            "card_button_url_4",
            "card_button_icon_4",
            "card_title_5",
            "card_body_5",
            "card_image_5",
            "card_button_label_5",
            "card_button_url_5",
            "card_button_icon_5",
            "card_title_6",
            "card_body_6",
            "card_image_6",
            "card_button_label_6",
            "card_button_url_6",
            "card_button_icon_6",
            "order",
            "is_active",
        ]
        widgets = {
            "eyebrow": forms.TextInput(attrs={"class": TEXT}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "heading_side": forms.Select(attrs={"class": SELECT}),
            "title_align": forms.Select(attrs={"class": SELECT}),
            "title_color": forms.TextInput(attrs={"class": TEXT, "type": "color"}),
            "text_align": forms.Select(attrs={"class": SELECT}),
            "layout": forms.Select(attrs={"class": SELECT}),
            "image_style": forms.Select(attrs={"class": SELECT}),
            "border_width": forms.NumberInput(
                attrs={"class": "ce-border-range", "type": "range", "min": 0, "max": 24}
            ),
            "collage_layout": forms.Select(attrs={"class": SELECT}),
            "image": forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "1200x800"}
            ),
            "collage_image_1": forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "600x600"}
            ),
            "collage_image_2": forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "600x600"}
            ),
            "collage_image_3": forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "600x600"}
            ),
            "collage_image_4": forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "600x600"}
            ),
            "image_alt": forms.TextInput(attrs={"class": TEXT}),
            "body": forms.Textarea(attrs={"class": TEXT, "rows": 7}),
            "button_count": forms.Select(attrs={"class": SELECT}),
            "button_style": forms.Select(attrs={"class": SELECT}),
            "button_color": forms.TextInput(attrs={"class": TEXT, "type": "color"}),
            "button_label": forms.TextInput(attrs={"class": TEXT}),
            "button_url": forms.TextInput(attrs={"class": TEXT}),
            "button2_label": forms.TextInput(attrs={"class": TEXT}),
            "button2_url": forms.TextInput(attrs={"class": TEXT}),
            "tiles_enabled": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "tiles_text": forms.Textarea(attrs={"class": TEXT, "rows": 4}),
            "display_mode": forms.Select(attrs={"class": SELECT}),
            "card_count": forms.Select(attrs={"class": SELECT}),
            "card_design": forms.Select(attrs={"class": SELECT}),
            "card_size": forms.Select(attrs={"class": SELECT}),
            "card_button_enabled": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }
        for spacing in (
            "padding_top",
            "padding_bottom",
            "padding_left",
            "padding_right",
            "margin_top",
            "margin_bottom",
            "margin_left",
            "margin_right",
        ):
            widgets[spacing] = forms.NumberInput(
                attrs={"class": TEXT, "min": 0, "max": 240}
            )
        for card_index in range(1, 7):
            widgets["card_title_%d" % card_index] = forms.TextInput(
                attrs={"class": TEXT}
            )
            widgets["card_body_%d" % card_index] = forms.Textarea(
                attrs={"class": TEXT, "rows": 3}
            )
            widgets["card_image_%d" % card_index] = forms.ClearableFileInput(
                attrs={"class": FILE, "data-crop-size": "600x400"}
            )
            widgets["card_button_label_%d" % card_index] = forms.TextInput(
                attrs={"class": TEXT}
            )
            widgets["card_button_url_%d" % card_index] = forms.TextInput(
                attrs={"class": TEXT}
            )


CustomPageSectionFormSet = forms.inlineformset_factory(
    CustomPage,
    CustomPageSection,
    form=CustomPageSectionForm,
    extra=1,
    can_delete=True,
    max_num=40,
    validate_max=True,
)


class CustomPageCtaForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    _icon_widget = forms.Select(attrs={"class": SELECT, "data-icon-select": "true"})

    button1_icon = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    button2_icon = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    button3_icon = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )
    button4_icon = forms.ChoiceField(
        choices=ICON_CHOICES, required=False, widget=_icon_widget
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        optional = ("gradient_color_2", "gradient_direction")
        for name, field in self.fields.items():
            if name.endswith("_color") or name in optional:
                field.required = False

    def clean(self):
        cleaned = super().clean()
        for name, field in self.fields.items():
            if (name.endswith("_color") or name in ("gradient_color_2", "gradient_direction")) and not cleaned.get(name):
                default = getattr(self.instance, name, None) or field.initial
                cleaned[name] = default or (
                    "right" if name == "gradient_direction" else "#ffffff"
                )
        return cleaned

    class Meta:
        model = CustomPageCta
        fields = [
            "title",
            "body",
            "background_color",
            "text_color",
            "title_color",
            "gradient_enabled",
            "gradient_color_2",
            "gradient_direction",
            "button_count",
            "button1_label",
            "button1_url",
            "button1_icon",
            "button1_color",
            "button1_text_color",
            "button2_label",
            "button2_url",
            "button2_icon",
            "button2_color",
            "button2_text_color",
            "button3_label",
            "button3_url",
            "button3_icon",
            "button3_color",
            "button3_text_color",
            "button4_label",
            "button4_url",
            "button4_icon",
            "button4_color",
            "button4_text_color",
            "order",
            "is_active",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "body": forms.Textarea(attrs={"class": TEXT, "rows": 4}),
            "background_color": forms.TextInput(attrs={"class": TEXT, "type": "color"}),
            "text_color": forms.TextInput(attrs={"class": TEXT, "type": "color"}),
            "title_color": forms.TextInput(attrs={"class": TEXT, "type": "color"}),
            "gradient_enabled": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "gradient_color_2": forms.TextInput(attrs={"class": TEXT, "type": "color"}),
            "gradient_direction": forms.Select(attrs={"class": SELECT}),
            "button_count": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }
        for index in range(1, 5):
            widgets["button%d_label" % index] = forms.TextInput(attrs={"class": TEXT})
            widgets["button%d_url" % index] = forms.TextInput(attrs={"class": TEXT})
            widgets["button%d_color" % index] = forms.TextInput(
                attrs={"class": TEXT, "type": "color"}
            )
            widgets["button%d_text_color" % index] = forms.TextInput(
                attrs={"class": TEXT, "type": "color"}
            )


CustomPageCtaFormSet = forms.inlineformset_factory(
    CustomPage,
    CustomPageCta,
    form=CustomPageCtaForm,
    extra=0,
    can_delete=True,
    max_num=10,
    validate_max=True,
)


DEFAULT_CTA = {
    "title": "Be Part of a Child's Brighter Future.",
    "body": (
        "Your support, partnership, and commitment can help create opportunities "
        "for children who need them most. Join HOCET in making education and a "
        "better future more accessible to orphaned and vulnerable children."
    ),
    "background_color": "#0580c7",
    "text_color": "#ffffff",
    "title_color": "#ffffff",
    "gradient_enabled": False,
    "gradient_color_2": "#046ea9",
    "gradient_direction": "right",
    "show_buttons": True,
    "button_count": 2,
    "button1_label": "Donate Now",
    "button1_url": "/get-involved/donate/",
    "button1_color": "#ffffff",
    "button1_text_color": "#0580c7",
    "button2_label": "Contact Us",
    "button2_url": "/contact/",
    "button2_color": "#ffffff",
    "button2_text_color": "#ffffff",
    "order": 0,
    "is_active": True,
}


class NavItemForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    icon = forms.ChoiceField(
        label="Icon",
        required=False,
        choices=[],
        widget=forms.Select(attrs={"class": SELECT}),
        help_text="Optional icon shown before the link name.",
    )
    target = forms.ChoiceField(
        label="Page / Link",
        required=False,
        choices=[],
        widget=forms.Select(attrs={"class": SELECT}),
        help_text="Choose the HOCET page this link opens.",
    )
    page = forms.ModelChoiceField(
        queryset=CustomPage.objects.filter(status=CustomPage.Status.PUBLISHED),
        required=False,
        label="Parent Page (custom)",
        widget=forms.Select(attrs={"class": SELECT}),
        help_text="Choose an existing page under Pages. Leave empty to use Page/Link or a Custom URL.",
    )

    class Meta:
        model = NavItem
        fields = ["label", "icon", "menu", "target", "page", "url", "order", "is_active"]
        widgets = {
            "label": forms.TextInput(attrs={"class": TEXT}),
            "menu": forms.Select(attrs={"class": SELECT}),
            "url": forms.TextInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["label"].label = "Name"
        self.fields["label"].help_text = "The words shown in the website menu."
        self.fields["icon"].choices = [
            ("", "No icon"),
            *[
                (f"ph ph-{value}", label)
                for value, label in ICON_CHOICES
                if value
            ],
        ]
        self.fields["target"].choices = page_link_choices()

    def clean(self):
        cleaned_data = super().clean()
        if not any(
            cleaned_data.get(name) for name in ("target", "page", "url")
        ):
            raise ValidationError(
                "Choose a Page/Link, Parent Page, or enter a Custom URL."
            )
        return cleaned_data


class NavDropdownForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = NavDropdown
        fields = ["title", "slug", "layout_type", "order", "is_active"]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "layout_type": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class NavColumnForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = NavColumn
        fields = ["dropdown", "title", "order", "is_active"]
        widgets = {
            "dropdown": forms.Select(attrs={"class": SELECT}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class NavLinkForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    icon = forms.ChoiceField(
        label="Icon",
        required=False,
        choices=[],
        widget=forms.Select(attrs={"class": SELECT}),
        help_text="Optional icon shown before the link name.",
    )

    class Meta:
        model = NavLink
        fields = [
            "dropdown",
            "column",
            "title",
            "url",
            "icon",
            "order",
            "is_header",
            "is_active",
        ]
        widgets = {
            "dropdown": forms.Select(attrs={"class": SELECT}),
            "column": forms.Select(attrs={"class": SELECT}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "url": forms.TextInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["column"].queryset = NavColumn.objects.select_related(
            "dropdown"
        ).order_by("dropdown__order", "order", "pk")
        self.fields["column"].empty_label = "No column (list dropdown)"
        self.fields["icon"].choices = [
            ("", "No icon"),
            *[(f"ph ph-{value}", label) for value, label in ICON_CHOICES if value],
        ]

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get("column") and not cleaned_data.get("dropdown"):
            raise ValidationError("Choose a dropdown or a column for this link.")
        if not cleaned_data.get("is_header") and not cleaned_data.get("url"):
            raise ValidationError("Enter a URL for this link, or mark it as a heading.")
        return cleaned_data


class NavigationMenuLabelsForm(forms.Form):
    """Rename the main dropdown headings shown in the website header."""

    nav_about = forms.CharField(
        label="About Us menu", max_length=120, required=False,
        widget=forms.TextInput(attrs={"class": TEXT}),
    )
    nav_programs = forms.CharField(
        label="Programs & Projects menu", max_length=120, required=False,
        widget=forms.TextInput(attrs={"class": TEXT}),
    )
    nav_news = forms.CharField(
        label="News & Events menu", max_length=120, required=False,
        widget=forms.TextInput(attrs={"class": TEXT}),
    )
    nav_involved = forms.CharField(
        label="Get Involved menu", max_length=120, required=False,
        widget=forms.TextInput(attrs={"class": TEXT}),
    )
    nav_contact = forms.CharField(
        label="Contact menu", max_length=120, required=False,
        widget=forms.TextInput(attrs={"class": TEXT}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        stored = {
            obj.key: (obj.value_en or obj.value)
            for obj in HomeText.objects.filter(key__in=self.fields)
        }
        for name, field in self.fields.items():
            field.initial = stored.get(name, "")

    def save(self):
        for key, value in self.cleaned_data.items():
            item, _created = HomeText.objects.get_or_create(key=key)
            item.value_en = value
            if not item.value:
                item.value = value
            item.save(update_fields=["value", "value_en"])
        clear_cache()


class PaymentMethodForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = PaymentMethod
        fields = [
            "name",
            "account_number",
            "account_name",
            "category",
            "logo",
            "is_active",
            "order",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "account_number": forms.TextInput(attrs={"class": TEXT}),
            "account_name": forms.TextInput(attrs={"class": TEXT}),
            "category": forms.Select(attrs={"class": SELECT}),
            "logo": forms.ClearableFileInput(attrs={"class": FILE}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }



class PaymentSettingsForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = PaymentSettings
        fields = ["whatsapp_number", "airtel_number", "nmb_number", "account_name"]
        widgets = {
            "whatsapp_number": forms.TextInput(attrs={"class": TEXT}),
            "airtel_number": forms.TextInput(attrs={"class": TEXT}),
            "nmb_number": forms.TextInput(attrs={"class": TEXT}),
            "account_name": forms.TextInput(attrs={"class": TEXT}),
        }


SOCIAL_ICON_CHOICES = [
    ("facebook", "Facebook"),
    ("youtube", "YouTube"),
    ("instagram", "Instagram"),
    ("tiktok", "TikTok"),
    ("x", "X (Twitter)"),
    ("linkedin", "LinkedIn"),
    ("whatsapp", "WhatsApp"),
]


class SocialMediaLinkForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    icon_class = forms.ChoiceField(
        label="Icon",
        required=False,
        choices=SOCIAL_ICON_CHOICES,
        widget=forms.Select(attrs={"class": SELECT}),
        help_text="Icon shown in the header and footer.",
    )

    class Meta:
        model = SocialMediaLink
        fields = ["platform", "url", "icon_class", "order", "is_active"]
        widgets = {
            "platform": forms.Select(attrs={"class": SELECT}),
            "url": forms.URLInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class EventTypeForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = EventType
        fields = [
            "name",
            "name_en",
            "description",
            "description_en",
            "icon",
            "cover_image",
            "order",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "name_en": forms.TextInput(attrs={"class": TEXT}),
            "description": forms.Textarea(attrs={"class": TEXT, "rows": 3}),
            "description_en": forms.Textarea(attrs={"class": TEXT, "rows": 3}),
            "icon": forms.Select(attrs={"class": SELECT}),
            "cover_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class EventAlbumForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = EventAlbum
        fields = [
            "event_type",
            "year",
            "title",
            "title_en",
            "summary",
            "summary_en",
            "cover_image",
            "card_image",
            "order",
        ]
        widgets = {
            "event_type": forms.Select(attrs={"class": SELECT}),
            "year": forms.NumberInput(attrs={"class": TEXT}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "title_en": forms.TextInput(attrs={"class": TEXT}),
            "summary": forms.Textarea(attrs={"class": TEXT, "rows": 3}),
            "summary_en": forms.Textarea(attrs={"class": TEXT, "rows": 3}),
            "cover_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "card_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }

    def clean_year(self):
        year = self.cleaned_data["year"]
        if year < 2000 or year > 2100:
            raise ValidationError("Please enter a year between 2000 and 2100.")
        return year


class EventPhotoForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and not self.is_bound:
            self.initial["allow_download"] = SiteSettings.load().download_gallery

    class Meta:
        model = EventPhoto
        fields = ["image", "title", "title_en", "caption", "caption_en", "allow_download", "order"]
        widgets = {
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "title_en": forms.TextInput(attrs={"class": TEXT}),
            "caption": forms.Textarea(attrs={"class": TEXT, "rows": 2}),
            "caption_en": forms.Textarea(attrs={"class": TEXT, "rows": 2}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class PageExtraSectionForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    image_upload = forms.ImageField(
        label="Upload image",
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": FILE}),
    )

    class Meta:
        model = PageExtraSection
        fields = ["page_key", "heading", "paragraphs", "text_align", "image", "image_alt", "order", "is_visible"]
        widgets = {
            "page_key": forms.Select(attrs={"class": SELECT}),
            "heading": forms.TextInput(attrs={"class": TEXT}),
            "paragraphs": forms.Textarea(attrs={"class": TEXTAREA, "rows": 6}),
            "text_align": forms.Select(attrs={"class": SELECT}),
            "image": forms.TextInput(attrs={"class": TEXT}),
            "image_alt": forms.TextInput(attrs={"class": TEXT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_visible": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["page_key"].choices = [(key, label) for key, label, _group in PUBLIC_PAGES]
        self.fields["paragraphs"].help_text = t("One paragraph per line.")
        self.fields["image"].help_text = t("Optional image path or URL. You can also upload an image below.")

    def save(self, commit=True):
        upload = self.cleaned_data.get("image_upload")
        if upload:
            name = f"pages/{timezone.now().strftime('%Y/%m')}/{upload.name}"
            self.instance.image = default_storage.url(default_storage.save(name, upload))
        return super().save(commit=commit)


class SiteTextForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = SiteText
        fields = ["key", "group", "sw", "en", "note"]
        widgets = {
            "key": forms.TextInput(attrs={"class": TEXT}),
            "group": forms.TextInput(attrs={"class": TEXT}),
            "sw": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "note": forms.TextInput(attrs={"class": TEXT}),
        }


class ChatbotFaqForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = FAQ
        fields = ["question", "answer", "language", "source", "is_active"]
        widgets = {
            "question": forms.TextInput(attrs={"class": TEXT}),
            "answer": forms.Textarea(attrs={"class": TEXTAREA, "rows": 5}),
            "language": forms.Select(attrs={"class": SELECT}),
            "source": forms.Select(attrs={"class": SELECT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class ChatbotSettingsForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = ChatbotSettings
        fields = ["model_name", "system_prompt"]
        widgets = {
            "model_name": forms.TextInput(attrs={"class": TEXT}),
            "system_prompt": forms.Textarea(attrs={"class": TEXTAREA, "rows": 10}),
        }


class ContactFormFieldForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = ContactFormField
        fields = [
            "key",
            "label",
            "placeholder",
            "field_type",
            "is_required",
            "order",
            "is_active",
        ]
        widgets = {
            "key": forms.TextInput(attrs={"class": TEXT}),
            "label": forms.TextInput(attrs={"class": TEXT}),
            "placeholder": forms.TextInput(attrs={"class": TEXT}),
            "field_type": forms.Select(attrs={"class": SELECT}),
            "is_required": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }

    def clean_key(self):
        key = self.cleaned_data["key"].strip()
        if key in ("id", "csrfmiddlewaretoken"):
            raise ValidationError("Choose a different field name.")
        taken = ContactFormField.all_objects.filter(key=key)
        if self.instance.pk:
            taken = taken.exclude(pk=self.instance.pk)
        if taken.exists():
            raise ValidationError("A field with this name already exists.")
        return key


ContactFormFieldFormSet = forms.modelformset_factory(
    ContactFormField,
    form=ContactFormFieldForm,
    extra=1,
    can_delete=True,
    max_num=30,
    validate_max=True,
)


class ContactRecipientForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = ContactRecipient
        fields = ["email", "is_active"]
        widgets = {
            "email": forms.EmailInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        taken = ContactRecipient.all_objects.filter(email__iexact=email)
        if self.instance.pk:
            taken = taken.exclude(pk=self.instance.pk)
        if taken.exists():
            raise ValidationError("This email is already registered.")
        return email


ContactRecipientFormSet = forms.modelformset_factory(
    ContactRecipient,
    form=ContactRecipientForm,
    extra=1,
    can_delete=True,
    max_num=50,
    validate_max=True,
)


class ContactDeliveryForm(HelpTextMixin, forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ["contact_email", "contact_share_all"]
        widgets = {
            "contact_email": forms.EmailInput(attrs={"class": TEXT}),
            "contact_share_all": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class PageEditorForm(HelpTextMixin, LiveValidationMixin, forms.Form):
    """Edit all text and images of a single public page."""

    def __init__(self, page_key, *args, **kwargs):
        self.page_key = page_key
        super().__init__(*args, **kwargs)
        self.groups = collect_fields(page_key)
        self.section_rows = collect_sections(page_key)
        self.section_map = {}
        self.field_map = {}
        self.initial_values = {}

        for row in self.section_rows:
            order_name = f"section_order__{row['index']}"
            visible_name = f"section_visible__{row['index']}"
            self.section_map[order_name] = ("order", row["key"])
            self.section_map[visible_name] = ("visible", row["key"])
            self.fields[order_name] = forms.IntegerField(
                label=f"Order — {row['label']}",
                min_value=0,
                required=False,
                initial=row["order"],
                widget=forms.NumberInput(attrs={"class": TEXT}),
            )
            self.fields[visible_name] = forms.BooleanField(
                label=f"Visible — {row['label']}",
                required=False,
                initial=row["is_visible"],
                widget=forms.CheckboxInput(attrs={"class": CHECKBOX}),
            )

        for group in self.groups:
            for item in group["fields"]:
                field_name = self._name(item["kind"], item["path"])
                self.field_map[field_name] = {
                    "path": item["path"],
                    "kind": item["kind"],
                }

                if item["kind"] == "image":
                    self.fields[field_name] = forms.ImageField(
                        label=item["label"],
                        required=False,
                        widget=forms.ClearableFileInput(attrs={"class": FILE}),
                    )
                    clear_name = self._name("clear", item["path"])
                    self.field_map[clear_name] = {
                        "path": item["path"],
                        "kind": "clear",
                    }
                    self.fields[clear_name] = forms.BooleanField(
                        label=t("Remove this image and use the default"),
                        required=False,
                        widget=forms.CheckboxInput(attrs={"class": CHECKBOX}),
                    )
                    if item["alt_path"]:
                        alt_name = self._name("text", item["alt_path"])
                        self.field_map[alt_name] = {
                            "path": item["alt_path"],
                            "kind": "text",
                        }
                        self.initial_values[alt_name] = item["base_alt"]
                        self.fields[alt_name] = forms.CharField(
                            label="Image alt text",
                            required=False,
                            initial=item["alt_value"],
                            widget=forms.TextInput(attrs={"class": TEXT}),
                            help_text=t("Example: HOCET students learning."),
                        )
                else:
                    widget = (
                        forms.Textarea(attrs={"class": TEXT, "rows": 3})
                        if item["is_long"]
                        else forms.TextInput(attrs={"class": TEXT})
                    )
                    self.initial_values[field_name] = item["base_value"]
                    self.fields[field_name] = forms.CharField(
                        label=item["label"],
                        required=False,
                        initial=item["value"],
                        widget=widget,
                        help_text=t(f"Example: Enter text for {item['label']}."),
                    )
                    align_name = self._name("align", item["path"])
                    self.field_map[align_name] = {
                        "path": item["path"],
                        "kind": "align",
                        "value": item["value"],
                    }
                    self.fields[align_name] = forms.ChoiceField(
                        label="Text alignment",
                        required=False,
                        choices=TextAlign.choices,
                        initial=item["text_align"],
                        widget=forms.Select(attrs={"class": SELECT}),
                    )

        self.add_live_validation()

        for row in self.section_rows:
            row["order_field"] = self[f"section_order__{row['index']}"]
            row["visible_field"] = self[f"section_visible__{row['index']}"]

        for group in self.groups:
            for item in group["fields"]:
                item["main"] = self[self._name(item["kind"], item["path"])]
                if item["kind"] == "image":
                    item["clear"] = self[self._name("clear", item["path"])]
                else:
                    item["align"] = self[self._name("align", item["path"])]
                if item["alt_path"]:
                    item["alt"] = self[self._name("text", item["alt_path"])]

    @staticmethod
    def _name(kind, path):
        return f"{kind}__{path}"

    def save(self):
        for name, meta in self.field_map.items():
            if meta["kind"] == "clear":
                if self.cleaned_data.get(name):
                    PageContentOverride.objects.filter(
                        page_key=self.page_key,
                        path=meta["path"],
                        kind=PageContentOverride.Kind.IMAGE,
                    ).delete()
                    alt_path = _alt_path(meta["path"])
                    if alt_path:
                        PageContentOverride.objects.filter(
                            page_key=self.page_key,
                            path=alt_path,
                            kind=PageContentOverride.Kind.TEXT,
                        ).delete()
                continue
            if meta["kind"] == "align":
                if name not in self.data:
                    continue
                value = self.cleaned_data.get(name) or TextAlign.LEFT
                obj = PageContentOverride.objects.filter(
                    page_key=self.page_key,
                    path=meta["path"],
                    kind=PageContentOverride.Kind.TEXT,
                ).first()
                if obj is None:
                    if value == TextAlign.LEFT:
                        continue
                    obj = PageContentOverride(
                        page_key=self.page_key,
                        path=meta["path"],
                        kind=PageContentOverride.Kind.TEXT,
                        value=meta.get("value", ""),
                    )
                obj.text_align = value
                obj.save()
                continue
            if name not in self.data and name not in self.files:
                continue
            value = self.cleaned_data.get(name)
            if meta["kind"] == "image":
                if not value:
                    continue
                obj, _created = PageContentOverride.objects.get_or_create(
                    page_key=self.page_key,
                    path=meta["path"],
                    defaults={"kind": PageContentOverride.Kind.IMAGE},
                )
                obj.kind = PageContentOverride.Kind.IMAGE
                obj.image = value
                obj.save()
            else:
                text = (value or "").strip()
                if text == self.initial_values.get(name, ""):
                    PageContentOverride.objects.filter(
                        page_key=self.page_key,
                        path=meta["path"],
                        kind=PageContentOverride.Kind.TEXT,
                    ).delete()
                    continue
                obj, _created = PageContentOverride.objects.get_or_create(
                    page_key=self.page_key,
                    path=meta["path"],
                    defaults={"kind": PageContentOverride.Kind.TEXT},
                )
                obj.kind = PageContentOverride.Kind.TEXT
                obj.value = text
                obj.save()

        for name, (kind, section_key) in self.section_map.items():
            if kind == "order" and name not in self.data:
                continue
            value = self.cleaned_data.get(name)
            if kind == "order" and value is None:
                continue
            obj, _created = PageSectionOrder.objects.get_or_create(
                page_key=self.page_key,
                section_key=section_key,
            )
            if kind == "order":
                obj.order = value
            else:
                obj.is_visible = bool(value)
            obj.save()


class ReportForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {
        "title": "title_en",
        "summary": "summary_en",
    }

    document = forms.FileField(
        label="PDF Document",
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": FILE}),
        help_text="Upload a PDF report (up to 10MB).",
    )

    class Meta:
        model = Report
        fields = [
            "title",
            "title_en",
            "slug",
            "category",
            "year",
            "summary",
            "summary_en",
            "document",
            "cover_image",
            "is_published",
            "order",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "title_en": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "category": forms.Select(attrs={"class": SELECT}),
            "year": forms.NumberInput(attrs={"class": TEXT, "min": 2000, "max": 2100}),
            "summary": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "summary_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "cover_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        widget = self.fields["document"].widget
        widget.attrs["accept"] = "application/pdf,.pdf"
        widget.attrs.pop("data-image-preview", None)
        widget.attrs["data-max-size"] = "10485760"

    def clean_document(self):
        document = self.cleaned_data.get("document")
        if document and document.size > 10 * 1024 * 1024:
            raise ValidationError("PDF ni kubwa sana. Upeo ni 10MB.")
        return document


class ImpactStatForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {
        "label": "label_en",
        "description": "description_en",
    }

    class Meta:
        model = ImpactStat
        fields = [
            "label",
            "label_en",
            "value",
            "description",
            "description_en",
            "icon",
            "order",
            "is_active",
        ]
        widgets = {
            "label": forms.TextInput(attrs={"class": TEXT}),
            "label_en": forms.TextInput(attrs={"class": TEXT}),
            "value": forms.TextInput(attrs={"class": TEXT}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 2}),
            "description_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 2}),
            "icon": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class ProgramForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {
        "title": "title_en",
        "subtitle": "subtitle_en",
        "objectives": "objectives_en",
        "beneficiaries": "beneficiaries_en",
        "activities": "activities_en",
        "achievements": "achievements_en",
    }

    class Meta:
        model = Program
        fields = [
            "title",
            "title_en",
            "slug",
            "subtitle",
            "subtitle_en",
            "image",
            "image_alt",
            "objectives",
            "objectives_en",
            "beneficiaries",
            "beneficiaries_en",
            "activities",
            "activities_en",
            "achievements",
            "achievements_en",
            "is_active",
            "order",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "title_en": forms.TextInput(attrs={"class": TEXT}),
            "slug": forms.TextInput(attrs={"class": TEXT}),
            "subtitle": forms.Textarea(attrs={"class": TEXTAREA, "rows": 2}),
            "subtitle_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 2}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "image_alt": forms.TextInput(attrs={"class": TEXT}),
            "objectives": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4}),
            "objectives_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4}),
            "beneficiaries": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "beneficiaries_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "activities": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "activities_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "achievements": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "achievements_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class VideoForm(HelpTextMixin, AutoTranslateMixin, LiveValidationMixin, forms.ModelForm):
    translate_fields = {
        "title": "title_en",
        "description": "description_en",
    }

    category = forms.ChoiceField(
        choices=Video.Category.choices,
        required=False,
        widget=forms.Select(attrs={"class": SELECT}),
    )
    status = forms.ChoiceField(
        choices=Video.Status.choices,
        required=False,
        widget=forms.Select(attrs={"class": SELECT}),
    )

    def clean_category(self):
        return self.cleaned_data["category"] or Video.Category.EDUCATION

    def clean_status(self):
        return self.cleaned_data["status"] or Video.Status.PUBLISHED

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["thumbnail"].label = "Thumbnail image (optional)"
        file_widget = self.fields["video_file"].widget
        file_widget.attrs["accept"] = "video/mp4,video/webm,video/quicktime,video/ogg"
        file_widget.attrs.pop("data-image-preview", None)
        file_widget.attrs["data-max-size"] = str(100 * 1024 * 1024)
        file_widget.attrs["data-error-file"] = str(
            "Choose a video file under 100MB."
        )

    def clean(self):
        cleaned_data = super().clean()
        url = (cleaned_data.get("video_url") or "").strip()
        if not url and not cleaned_data.get("video_file") and not self.instance.pk:
            self.add_error(
                "video_url", "Add a YouTube/video link or upload a video file."
            )
        upload = cleaned_data.get("video_file")
        if upload:
            extension = upload.name.rsplit(".", 1)[-1].lower()
            if extension not in {"mp4", "webm", "mov", "m4v", "ogg"}:
                self.add_error(
                    "video_file", "Use an MP4, WebM, MOV or OGG video file."
                )
            elif upload.size > 100 * 1024 * 1024:
                self.add_error("video_file", "Video files must be under 100MB.")
        return cleaned_data

    class Meta:
        model = Video
        fields = [
            "title",
            "title_en",
            "description",
            "description_en",
            "video_url",
            "video_file",
            "thumbnail",
            "category",
            "duration",
            "status",
            "is_active",
            "order",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "title_en": forms.TextInput(attrs={"class": TEXT}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "description_en": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "video_url": forms.URLInput(attrs={"class": TEXT}),
            "video_file": forms.ClearableFileInput(attrs={"class": FILE}),
            "thumbnail": forms.ClearableFileInput(attrs={"class": FILE}),
            "category": forms.Select(attrs={"class": SELECT}),
            "duration": forms.TextInput(attrs={"class": TEXT}),
            "publish_date": forms.DateInput(attrs={"class": TEXT, "type": "date"}),
            "status": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class PurposePageForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = PurposePage
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = FILE if isinstance(field, forms.ImageField) else TEXT
            field.widget.attrs.setdefault("class", css)
            if name.endswith("_text") or name in ("subtitle", "cta_title", "mission_title", "vision_title", "commitment_title"):
                field.widget = forms.Textarea(attrs={"class": TEXTAREA, "rows": 3})


class LeaderForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = Leader
        fields = ("name", "role", "photo", "bio", "order", "is_active")
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "role": forms.TextInput(attrs={"class": TEXT}),
            "photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "bio": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class TrusteeForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = Trustee
        fields = ("name", "role", "photo", "bio", "order", "is_active")
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "role": forms.TextInput(attrs={"class": TEXT}),
            "photo": forms.ClearableFileInput(attrs={"class": FILE}),
            "bio": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class LegalDocumentForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = LegalDocument
        fields = ("name", "file", "status", "order")
        widgets = {
            "name": forms.TextInput(attrs={"class": TEXT}),
            "file": forms.ClearableFileInput(
                attrs={"class": FILE, "accept": "application/pdf,.pdf"}
            ),
            "status": forms.Select(attrs={"class": SELECT}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }


class SafeguardingPolicyForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = SafeguardingPolicy
        fields = ("title", "pdf", "last_updated", "is_active")
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "pdf": forms.ClearableFileInput(
                attrs={"class": FILE, "accept": "application/pdf,.pdf"}
            ),
            "last_updated": forms.DateInput(attrs={"class": TEXT, "type": "date"}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class SuccessStoryForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = SuccessStory
        fields = (
            "title",
            "hero_title",
            "hero_description",
            "hero_image",
            "quote",
            "category",
            "cover_image",
            "before_image",
            "after_image",
            "summary",
            "story",
            "achievements",
            "contribution",
            "content",
            "status",
            "is_featured",
            "published_at",
            "order",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": TEXT}),
            "hero_title": forms.TextInput(attrs={"class": TEXT}),
            "hero_description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "hero_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "quote": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "category": forms.Select(attrs={"class": SELECT}),
            "cover_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "before_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "after_image": forms.ClearableFileInput(attrs={"class": FILE}),
            "summary": forms.Textarea(attrs={"class": TEXTAREA, "rows": 3}),
            "story": forms.Textarea(attrs={"class": TEXTAREA, "rows": 8}),
            "achievements": forms.Textarea(
                attrs={"class": TEXTAREA, "rows": 4, "placeholder": "One achievement per line"}
            ),
            "contribution": forms.Textarea(
                attrs={"class": TEXTAREA, "rows": 4, "placeholder": "One contribution per line"}
            ),
            "content": forms.Textarea(attrs={"class": TEXTAREA, "rows": 8}),
            "status": forms.Select(attrs={"class": SELECT}),
            "is_featured": forms.CheckboxInput(attrs={"class": CHECKBOX}),
            "published_at": forms.DateInput(attrs={"class": TEXT, "type": "date"}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
        }
        labels = {
            "title": "Name",
            "status": "Published",
            "before_image": "Before HOCET image",
            "after_image": "After HOCET image",
        }


class SchoolMilestoneForm(HelpTextMixin, LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = SchoolMilestone
        fields = ["year", "title", "description", "image", "order", "is_active"]
        widgets = {
            "year": forms.TextInput(attrs={"class": TEXT, "placeholder": "2007"}),
            "title": forms.TextInput(attrs={"class": TEXT}),
            "description": forms.Textarea(attrs={"class": TEXTAREA, "rows": 4}),
            "image": forms.ClearableFileInput(attrs={"class": FILE}),
            "order": forms.NumberInput(attrs={"class": TEXT}),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }


class ProgramPageFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.ClearableFileInput):
                css = FILE
            elif isinstance(widget, forms.Textarea):
                css = TEXTAREA
                widget.attrs.setdefault("rows", 3)
            elif isinstance(widget, forms.Select):
                css = SELECT
            elif isinstance(widget, forms.CheckboxInput):
                css = CHECKBOX
            else:
                css = TEXT
            widget.attrs.setdefault("class", css)


class ChildWelfarePageForm(
    ProgramPageFormMixin, LiveValidationMixin, forms.ModelForm
):
    class Meta:
        model = ChildWelfarePage
        fields = "__all__"


class EducationSupportPageForm(
    ProgramPageFormMixin, LiveValidationMixin, forms.ModelForm
):
    class Meta:
        model = EducationSupportPage
        fields = "__all__"


class HealthNutritionPageForm(
    ProgramPageFormMixin, LiveValidationMixin, forms.ModelForm
):
    class Meta:
        model = HealthNutritionPage
        fields = "__all__"


class CommunityOutreachPageForm(
    ProgramPageFormMixin, LiveValidationMixin, forms.ModelForm
):
    class Meta:
        model = CommunityOutreachPage
        fields = "__all__"


class ManualPaymentForm(LiveValidationMixin, forms.ModelForm):
    class Meta:
        model = ManualPayment
        fields = ("name", "phone", "amount", "payment_method", "description")
        widgets = {
            "name": forms.TextInput(
                attrs={"class": MANUAL_INPUT, "placeholder": "Example: John Doe"}
            ),
            "phone": forms.TextInput(
                attrs={"class": MANUAL_INPUT, "placeholder": "Example: 0754 123 456"}
            ),
            "amount": forms.NumberInput(
                attrs={"class": MANUAL_INPUT, "min": 1, "placeholder": "Example: 15000"}
            ),
            "payment_method": forms.Select(attrs={"class": MANUAL_SELECT}),
            "description": forms.Textarea(
                attrs={
                    "class": MANUAL_TEXTAREA,
                    "rows": 3,
                    "placeholder": "Example: Alilipia Goats 1 Piece",
                }
            ),
        }
        labels = {
            "name": "Full name",
            "phone": "Phone number",
            "amount": "Amount paid (TZS)",
            "payment_method": "Payment method",
            "description": "Description",
        }

