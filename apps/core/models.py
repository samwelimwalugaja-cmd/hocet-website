from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone

from .content import t


class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        STAFF = "STAFF", "Staff"

    role = models.CharField(max_length=10, choices=Roles.choices, default=Roles.STAFF)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    phone = models.CharField(max_length=40, blank=True, default="")

    @property
    def is_hocet_admin(self):
        return self.is_superuser or self.role == self.Roles.ADMIN

    @property
    def avatar_url(self):
        return self.avatar.url if self.avatar else ""


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TextAlign(models.TextChoices):
    LEFT = "left", "Left"
    CENTER = "center", "Center"
    RIGHT = "right", "Right"
    JUSTIFY = "justify", "Justify"


class TextAlignModel(models.Model):
    """Shared text alignment choice for staff-editable content."""

    text_align = models.CharField(
        max_length=10,
        choices=TextAlign.choices,
        default=TextAlign.LEFT,
        blank=True,
    )

    class Meta:
        abstract = True


class SoftDeleteQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(is_deleted=False)

    def dead(self):
        return self.filter(is_deleted=True)

    def delete(self):
        return self.update(is_deleted=True, deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)

    def alive(self):
        return self.get_queryset().alive()

    def dead(self):
        return self.model.all_objects.dead()


class AllObjectsManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db)

    def alive(self):
        return self.get_queryset().alive()

    def dead(self):
        return self.get_queryset().dead()


class SoftDeleteModel(TimeStampedModel):
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])


class ContactMessage(SoftDeleteModel):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True, default="")
    subject = models.CharField(max_length=160)
    message = models.TextField()
    extra = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    is_starred = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "contact message"
        verbose_name_plural = "contact messages"

    def __str__(self):
        return f"{self.name} — {self.subject}"


class HeroSlide(SoftDeleteModel):
    title = models.CharField(max_length=160, blank=True)
    image = models.ImageField(upload_to="hero/", blank=True)
    alt_text = models.CharField(max_length=200, blank=True)
    alt_text_en = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "hero slide"
        verbose_name_plural = "hero slides"

    def __str__(self):
        return self.title or f"Hero {self.pk}"

    @property
    def image_url(self):
        name = str(self.image)
        if not name:
            return ""
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            from django.templatetags.static import static

            return static(name)
        return self.image.url

    @property
    def display_alt_text(self):
        return self.alt_text_en or self.alt_text


class SiteSettings(models.Model):
    """Editable website content that is not tied to a content model."""

    founder_name = models.CharField(max_length=120, default="Hezekia Mwalugaja")
    founder_role = models.CharField(max_length=160, default="Founder and Director")
    founder_photo = models.ImageField(upload_to="site/", blank=True)

    institution_name = models.CharField(
        max_length=160, default="Hananasif Orphanage Centre Trust Fund"
    )
    trusteeship_ref = models.CharField(max_length=80, default="3140")
    tin = models.CharField(max_length=80, default="104626890")
    school_name = models.CharField(max_length=120, default="HOCET Secondary School")
    school_reg_number = models.CharField(max_length=80, default="S5068")
    necta_centre_number = models.CharField(max_length=80, default="S5661")

    logo = models.ImageField(upload_to="site/", blank=True)
    favicon = models.ImageField(upload_to="site/", blank=True)
    school_logo = models.ImageField(
        upload_to="site/",
        blank=True,
        help_text="Logo shown on HOCET Secondary School pages.",
    )

    primary_color = models.CharField(max_length=7, default="#0580c7")
    secondary_color = models.CharField(max_length=7, default="#046ea9")
    header_bg_color = models.CharField(max_length=7, default="#0580c7")
    footer_bg_color = models.CharField(max_length=7, default="#0580c7")
    text_color = models.CharField(max_length=7, default="#333333")
    heading_color = models.CharField(max_length=7, default="#333333")
    background_color = models.CharField(max_length=7, default="#ffffff")

    phone = models.CharField(max_length=40, blank=True, default="")
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    map_embed_url = models.URLField(
        max_length=500,
        blank=True,
        default="https://www.google.com/maps?q=55H6%2BR2X%2C+Bonyokwa+St%2C+Dar+es+Salaam&output=embed",
        help_text="Google Maps embed URL for the HOCET Head Office.",
    )
    school_map_embed_url = models.URLField(
        max_length=500,
        blank=True,
        default="https://www.google.com/maps?q=R9RC%2BQ3W%2C+Shungubweni&output=embed",
        help_text="Google Maps embed URL for HOCET Secondary School.",
    )

    download_hero = models.BooleanField(default=False)
    download_news = models.BooleanField(default=False)
    download_projects = models.BooleanField(default=False)
    download_shop = models.BooleanField(default=False)
    download_gallery = models.BooleanField(default=True)
    download_team = models.BooleanField(default=False)

    contact_email = models.EmailField(
        blank=True,
        default="",
        help_text="Address that receives messages sent from the website contact form.",
    )
    contact_share_all = models.BooleanField(
        default=False,
        help_text="Also send a copy to every registered @hocet.or.tz email address.",
    )

    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)

    dashboard_footer_copyright = models.CharField(
        max_length=220, default="© 2026 HOCET. All Rights Reserved.", blank=True
    )
    dashboard_footer_about_label = models.CharField(max_length=80, default="About", blank=True)
    dashboard_footer_about_url = models.CharField(max_length=300, blank=True)
    dashboard_footer_privacy_label = models.CharField(max_length=80, default="Privacy", blank=True)
    dashboard_footer_privacy_url = models.CharField(max_length=300, blank=True)
    dashboard_footer_terms_label = models.CharField(max_length=80, default="Terms", blank=True)
    dashboard_footer_terms_url = models.CharField(max_length=300, blank=True)
    dashboard_footer_contact_label = models.CharField(max_length=80, default="Contact", blank=True)
    dashboard_footer_contact_url = models.CharField(max_length=300, blank=True)
    dashboard_footer_designed_by = models.CharField(
        max_length=120, default="Samweli Mwalugaja", blank=True
    )
    dashboard_footer_designed_by_url = models.CharField(max_length=300, blank=True)

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return "HOCET website settings"

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def founder_photo_url(self):
        return self.founder_photo.url if self.founder_photo else ""

    @property
    def logo_url(self):
        return self.logo.url if self.logo else ""

    @property
    def favicon_url(self):
        return self.favicon.url if self.favicon else ""

    @property
    def school_logo_url(self):
        if self.school_logo:
            return self.school_logo.url
        return static("images/logos/hocet_blue_logo.png")

    @property
    def legal_details(self):
        return [
            f"Institution Name: {self.institution_name}.",
            f"Trusteeship Registration Reference: {self.trusteeship_ref}.",
            f"Taxpayer Identification Number (TIN): {self.tin}.",
            f"School Name: {self.school_name}.",
            f"School Registration Number: {self.school_reg_number}.",
            f"NECTA Examination Centre Number: {self.necta_centre_number}.",
        ]


class SiteText(models.Model):
    key = models.CharField(max_length=160, unique=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = AllObjectsManager()
    sw = models.TextField(blank=True)
    en = models.TextField(blank=True)
    group = models.CharField(max_length=80, default="General")
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["group", "key"]
        verbose_name = "site text"
        verbose_name_plural = "site texts"

    def __str__(self):
        return self.key

    @property
    def value(self):
        return self.sw or self.en

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at"])


class ContactFormField(SoftDeleteModel):
    """A staff-editable field on the public contact form."""

    class FieldType(models.TextChoices):
        TEXT = "text", "Short text"
        EMAIL = "email", "Email address"
        TEL = "tel", "Phone number"
        TEXTAREA = "textarea", "Long text"
        NUMBER = "number", "Number"

    key = models.SlugField(max_length=60, unique=True)
    label = models.CharField(max_length=120)
    placeholder = models.CharField(max_length=160, blank=True)
    field_type = models.CharField(
        max_length=16, choices=FieldType.choices, default=FieldType.TEXT
    )
    is_required = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "contact form field"
        verbose_name_plural = "contact form fields"

    def __str__(self):
        return self.label


class ContactRecipient(SoftDeleteModel):
    """An email address that can receive copies of contact messages."""

    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["email"]
        verbose_name = "contact email recipient"
        verbose_name_plural = "contact email recipients"

    def __str__(self):
        return self.email


class AboutPage(TextAlignModel, models.Model):
    """Singleton, staff-editable content for the public About HOCET page."""

    title = models.CharField(max_length=160, default="About HOCET")
    eyebrow = models.CharField(max_length=120, default="About Us")
    subtitle = models.TextField(
        default=(
            "More than two decades of care, education and hope for orphaned "
            "and vulnerable children."
        )
    )
    hero_image = models.ImageField(upload_to="about/", blank=True)
    hero_image_alt = models.CharField(max_length=220, default="HOCET children together")

    story_eyebrow = models.CharField(max_length=120, default="Our Story")
    story_heading = models.CharField(max_length=200, default="A journey of care and opportunity")
    story_lead = models.TextField(
        default=(
            "From a small commitment to children in need, HOCET has grown into "
            "a centre of learning, care and hope."
        )
    )
    milestone_2002_year = models.CharField(max_length=10, default="2002")
    milestone_2002_title = models.CharField(max_length=160, default="HOCET was founded")
    milestone_2002_body = models.TextField(
        default=(
            "HOCET was established with a commitment to supporting orphaned "
            "and vulnerable children."
        )
    )
    milestone_2007_year = models.CharField(max_length=10, default="2007")
    milestone_2007_title = models.CharField(max_length=160, default="HOCET Secondary School")
    milestone_2007_body = models.TextField(
        default=(
            "Historical institutional records identify 2007 as the year HOCET "
            "Secondary School was co-founded by HOCET and Kujali International."
        )
    )

    who_eyebrow = models.CharField(max_length=120, default="Who We Are")
    who_heading = models.CharField(max_length=200, default="Supporting every child to thrive")
    who_about_title = models.CharField(max_length=160, default="Who We Are")
    who_about_body = models.TextField(
        default=(
            "HOCET is an institution dedicated to supporting orphaned and "
            "vulnerable children through education, care and opportunities for "
            "personal development."
        )
    )
    who_responsibility_title = models.CharField(max_length=160, default="Our Responsibility")
    who_responsibility_body = models.TextField(
        default=(
            "We seek to create an environment where children can develop their "
            "abilities through learning, guidance, encouragement and responsible "
            "support."
        )
    )

    vision_title = models.CharField(max_length=160, default="Our Vision")
    vision_body = models.TextField(
        default=(
            "A society where orphaned and vulnerable children have access to "
            "quality education, meaningful opportunities and the support needed "
            "to build independent and productive futures."
        )
    )
    mission_title = models.CharField(max_length=160, default="Our Mission")
    mission_body = models.TextField(
        default=(
            "To support orphaned and vulnerable children through education, care "
            "and opportunities that promote personal growth, responsibility and "
            "self-reliance."
        )
    )
    values_eyebrow = models.CharField(max_length=120, default="Core Values")
    values_heading = models.CharField(max_length=200, default="The principles we live by")

    approach_eyebrow = models.CharField(max_length=120, default="Our Approach")
    approach_heading = models.CharField(max_length=200, default="How we make a difference")

    school_eyebrow = models.CharField(max_length=120, default="HOCET Secondary School")
    school_heading = models.CharField(max_length=200, default="Education that opens doors")
    school_body = models.TextField(
        default=(
            "HOCET Secondary School is part of the institution's commitment to "
            "supporting educational opportunities for orphaned and vulnerable "
            "young people."
        )
    )
    school_button_label = models.CharField(
        max_length=160, default="Explore HOCET Secondary School"
    )
    school_url_name = models.CharField(max_length=120, default="core:our_school")

    cta_title = models.CharField(
        max_length=200, default="Be Part of a Child's Brighter Future."
    )
    cta_body = models.TextField(
        default=(
            "Your support can give a child the care, education and opportunity "
            "they deserve. Stand with HOCET and help build brighter futures."
        )
    )
    cta_primary_label = models.CharField(max_length=120, default="Get Involved")
    cta_primary_url_name = models.CharField(max_length=120, default="core:involved")
    cta_secondary_label = models.CharField(max_length=120, default="Become a Partner")
    cta_secondary_url_name = models.CharField(max_length=120, default="core:partner")

    class Meta:
        verbose_name = "About page"
        verbose_name_plural = "About page"

    def __str__(self):
        return self.title

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    def get_absolute_url(self):
        return reverse("core:about")

    @property
    def image(self):
        if self.hero_image:
            return self.hero_image.url
        return "img/hero/hero-1.jpg"

    @property
    def parent(self):
        return ""

    @property
    def parent_url(self):
        return ""

    @property
    def timeline(self):
        return [
            {
                "year": self.milestone_2002_year,
                "title": self.milestone_2002_title,
                "body": self.milestone_2002_body,
            },
            {
                "year": self.milestone_2007_year,
                "title": self.milestone_2007_title,
                "body": self.milestone_2007_body,
            },
        ]


class AboutCoreValue(models.Model):
    """A core value shown on the About HOCET page."""

    page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name="core_values")
    title = models.CharField(max_length=120)
    body = models.TextField(blank=True)
    icon = models.CharField(max_length=40, default="heart")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "core value"
        verbose_name_plural = "core values"

    def __str__(self):
        return self.title


class AboutApproach(models.Model):
    """An approach card shown on the About HOCET page."""

    page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name="approaches")
    title = models.CharField(max_length=120)
    body = models.TextField(blank=True)
    icon = models.CharField(max_length=40, default="heart")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "approach"
        verbose_name_plural = "approaches"

    def __str__(self):
        return self.title


class HomeText(models.Model):
    key = models.CharField(max_length=80, unique=True)
    label = models.CharField(max_length=160, blank=True)
    section = models.CharField(max_length=40, default="Website")
    value = models.TextField(blank=True)
    value_en = models.TextField(blank=True)

    class Meta:
        ordering = ["section", "label"]

    def __str__(self):
        return self.label or self.key


class HomeImage(models.Model):
    key = models.CharField(max_length=80, unique=True)
    label = models.CharField(max_length=160, blank=True)
    section = models.CharField(max_length=40, default="Website")
    image = models.ImageField(upload_to="home/", blank=True)
    alt = models.CharField(max_length=220, blank=True)
    alt_en = models.CharField(max_length=220, blank=True)

    class Meta:
        ordering = ["section", "label"]

    def __str__(self):
        return self.label or self.key


class HomeSectionOrder(models.Model):
    """Staff-controlled position of a homepage section on the public site."""

    key = models.CharField(max_length=40, unique=True)
    order = models.PositiveSmallIntegerField(default=0)
    after_footer = models.BooleanField(default=False)
    is_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "key"]

    def __str__(self):
        return self.key


class MenuLocation(models.TextChoices):
    NONE = "none", "Not in menu"
    ABOUT = "about", "About dropdown"
    PROGRAMS = "programs", "Programs dropdown"
    PROJECTS = "projects", "Projects dropdown"
    GALLERY = "gallery", "Gallery dropdown"
    NEWS = "news", "News & Events dropdown"
    INVOLVED = "involved", "Get Involved dropdown"


class CustomPage(TextAlignModel, SoftDeleteModel):
    """A staff-created public page with editable hero image and body text."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    class HeroStyle(models.TextChoices):
        IMAGE = "image", "Hero image"
        CUSTOM = "custom", "Custom background (no hero image)"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    eyebrow = models.CharField(max_length=120, blank=True)
    subtitle = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="pages/", blank=True)
    hero_image_alt = models.CharField(max_length=220, blank=True)
    hero_style = models.CharField(
        max_length=20, choices=HeroStyle.choices, default=HeroStyle.IMAGE
    )
    hero_background_color = models.CharField(max_length=20, default="#02263c")
    body = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PUBLISHED)
    show_in_nav = models.BooleanField(default=False)
    nav_menu = models.CharField(
        max_length=20, choices=MenuLocation.choices, default=MenuLocation.NONE
    )
    nav_label = models.CharField(max_length=120, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:custom_page", kwargs={"slug": self.slug})

    @property
    def hero_url(self):
        if self.hero_image:
            return self.hero_image.url
        from django.templatetags.static import static

        return static("img/hero/hero-1.jpg")

    @property
    def paragraphs(self):
        return [block.strip() for block in self.body.split("\n\n") if block.strip()]


class CustomPageCta(models.Model):
    """A rounded call-to-action box that can be added to any custom page."""

    page = models.ForeignKey(CustomPage, related_name="cta_boxes", on_delete=models.CASCADE)
    title = models.CharField(
        max_length=200, default="Be Part of a Child's Brighter Future."
    )
    body = models.TextField(
        default=(
            "Your support, partnership, and commitment can help create opportunities "
            "for children who need them most. Join HOCET in making education and a "
            "better future more accessible to orphaned and vulnerable children."
        )
    )
    class GradientDirection(models.TextChoices):
        RIGHT = "right", "Left to right"
        DOWN = "down", "Top to bottom"
        DIAGONAL = "diagonal", "Diagonal"

    background_color = models.CharField(max_length=20, default="#0580c7")
    text_color = models.CharField(max_length=20, default="#ffffff")
    title_color = models.CharField(max_length=20, default="#ffffff")
    gradient_enabled = models.BooleanField(default=False)
    gradient_color_2 = models.CharField(max_length=20, default="#046ea9")
    gradient_direction = models.CharField(
        max_length=10, choices=GradientDirection.choices, default=GradientDirection.RIGHT
    )
    show_buttons = models.BooleanField(default=True)
    button_count = models.PositiveSmallIntegerField(
        choices=((0, "No buttons"), (1, "One button"), (2, "Two buttons"),
                 (3, "Three buttons"), (4, "Four buttons")),
        default=2,
    )
    button1_label = models.CharField(max_length=120, blank=True, default="Donate Now")
    button1_url = models.CharField(
        max_length=300, blank=True, default="/get-involved/donate/"
    )
    button1_icon = models.CharField(max_length=40, blank=True, default="")
    button1_color = models.CharField(max_length=20, blank=True, default="#ffffff")
    button1_text_color = models.CharField(max_length=20, blank=True, default="#0580c7")
    button2_label = models.CharField(max_length=120, blank=True, default="Contact Us")
    button2_url = models.CharField(max_length=300, blank=True, default="/contact/")
    button2_icon = models.CharField(max_length=40, blank=True, default="")
    button2_color = models.CharField(max_length=20, blank=True, default="#ffffff")
    button2_text_color = models.CharField(max_length=20, blank=True, default="#ffffff")
    button3_label = models.CharField(max_length=120, blank=True)
    button3_url = models.CharField(max_length=300, blank=True)
    button3_icon = models.CharField(max_length=40, blank=True, default="")
    button3_color = models.CharField(max_length=20, blank=True, default="#ffffff")
    button3_text_color = models.CharField(max_length=20, blank=True, default="#0580c7")
    button4_label = models.CharField(max_length=120, blank=True)
    button4_url = models.CharField(max_length=300, blank=True)
    button4_icon = models.CharField(max_length=40, blank=True, default="")
    button4_color = models.CharField(max_length=20, blank=True, default="#ffffff")
    button4_text_color = models.CharField(max_length=20, blank=True, default="#0580c7")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.title or "Call-to-action box"

    @property
    def buttons(self):
        result = []
        for index in range(1, 5):
            label = getattr(self, "button%d_label" % index)
            if not label:
                continue
            result.append(
                {
                    "label": label,
                    "url": getattr(self, "button%d_url" % index),
                    "icon": getattr(self, "button%d_icon" % index, ""),
                    "color": getattr(self, "button%d_color" % index) or "#ffffff",
                    "text_color": getattr(self, "button%d_text_color" % index) or "#0580c7",
                }
            )
        return result[: self.button_count]

    @property
    def background_style(self):
        if not self.gradient_enabled:
            return "background-color:%s" % self.background_color
        direction = {
            "right": "90deg",
            "down": "180deg",
            "diagonal": "135deg",
        }.get(self.gradient_direction, "90deg")
        return "background-image:linear-gradient(%s, %s, %s)" % (
            direction,
            self.background_color,
            self.gradient_color_2,
        )


class CustomPageSection(models.Model):
    """A repeatable, independently styled content block on a custom page."""

    class Layout(models.TextChoices):
        TEXT = "text", "Text only"
        IMAGE_LEFT = "image-left", "Image left, text right"
        IMAGE_RIGHT = "image-right", "Text left, image right"
        IMAGE_TOP = "image-top", "Image above text"

    class ImageStyle(models.TextChoices):
        PLAIN = "plain", "Plain"
        ROUNDED = "rounded", "Rounded corners"
        BORDERED = "bordered", "Modern border"
        COLLAGE = "collage", "Modern collage"
        SHADOW = "shadow", "Soft shadow"

    class CollageLayout(models.TextChoices):
        GRID = "grid", "Four equal tiles"
        MOSAIC = "mosaic", "One large, two small"
        FEATURE = "feature", "Feature with three tiles"
        STRIP = "strip", "Three wide tiles"

    class Align(models.TextChoices):
        LEFT = "left", "Left"
        CENTER = "center", "Centered"
        RIGHT = "right", "Right"
        JUSTIFY = "justify", "Justified"

    class HeadingSide(models.TextChoices):
        TEXT = "text", "Next to the paragraph"
        IMAGE = "image", "Next to the picture"

    class ButtonStyle(models.TextChoices):
        PILL = "pill", "Pill"
        ROUNDED = "rounded", "Rounded"
        SQUARE = "square", "Square"

    class DisplayMode(models.TextChoices):
        DEFAULT = "default", "Default arrangement"
        CARDS = "cards", "Cards"

    class CardDesign(models.TextChoices):
        SIMPLE = "simple", "Simple"
        BORDERED = "bordered", "Bordered"
        SHADOW = "shadow", "Soft shadow"
        IMAGE_TOP = "image-top", "Image on top"

    class CardSize(models.TextChoices):
        COMPACT = "compact", "Compact"
        REGULAR = "regular", "Regular"
        TALL = "tall", "Tall"

    page = models.ForeignKey(CustomPage, related_name="sections", on_delete=models.CASCADE)
    eyebrow = models.CharField(max_length=120, blank=True)
    title = models.CharField(max_length=200, blank=True)
    heading_side = models.CharField(
        max_length=10, choices=HeadingSide.choices, default=HeadingSide.TEXT
    )
    title_align = models.CharField(
        max_length=10, choices=Align.choices, default=Align.LEFT
    )
    title_color = models.CharField(max_length=20, default="#0f172a")
    text_align = models.CharField(
        max_length=10, choices=Align.choices, default=Align.LEFT
    )
    body = models.TextField(blank=True)
    image = models.ImageField(upload_to="pages/sections/", blank=True)
    image_alt = models.CharField(max_length=220, blank=True)
    layout = models.CharField(max_length=20, choices=Layout.choices, default=Layout.TEXT)
    image_style = models.CharField(
        max_length=20, choices=ImageStyle.choices, default=ImageStyle.PLAIN
    )
    border_width = models.PositiveSmallIntegerField(default=0)
    collage_layout = models.CharField(
        max_length=20,
        choices=CollageLayout.choices,
        default=CollageLayout.GRID,
    )
    collage_image_1 = models.ImageField(upload_to="pages/sections/collage/", blank=True)
    collage_image_2 = models.ImageField(upload_to="pages/sections/collage/", blank=True)
    collage_image_3 = models.ImageField(upload_to="pages/sections/collage/", blank=True)
    collage_image_4 = models.ImageField(upload_to="pages/sections/collage/", blank=True)
    button_count = models.PositiveSmallIntegerField(
        choices=((0, "No buttons"), (1, "One button"), (2, "Two buttons")), default=1
    )
    button_style = models.CharField(
        max_length=10, choices=ButtonStyle.choices, default=ButtonStyle.PILL
    )
    button_color = models.CharField(max_length=20, default="#0580c7")
    button_label = models.CharField(max_length=120, blank=True)
    button_url = models.CharField(max_length=300, blank=True)
    button_icon = models.CharField(max_length=40, blank=True, default="")
    button2_label = models.CharField(max_length=120, blank=True)
    button2_url = models.CharField(max_length=300, blank=True)
    button2_icon = models.CharField(max_length=40, blank=True, default="")
    tiles_enabled = models.BooleanField(default=False)
    tiles_text = models.TextField(
        blank=True,
        default=(
            "Education\nAccommodation and safety\nHealth and Nutrition\nLIFE SKILLS"
        ),
    )
    padding_top = models.PositiveSmallIntegerField(default=64)
    padding_bottom = models.PositiveSmallIntegerField(default=64)
    padding_left = models.PositiveSmallIntegerField(default=0)
    padding_right = models.PositiveSmallIntegerField(default=0)
    margin_top = models.PositiveSmallIntegerField(default=0)
    margin_bottom = models.PositiveSmallIntegerField(default=0)
    margin_left = models.PositiveSmallIntegerField(default=0)
    margin_right = models.PositiveSmallIntegerField(default=0)
    display_mode = models.CharField(
        max_length=12, choices=DisplayMode.choices, default=DisplayMode.DEFAULT
    )
    card_count = models.PositiveSmallIntegerField(
        choices=tuple((value, str(value)) for value in range(1, 7)), default=3
    )
    card_design = models.CharField(
        max_length=12, choices=CardDesign.choices, default=CardDesign.SIMPLE
    )
    card_size = models.CharField(
        max_length=12, choices=CardSize.choices, default=CardSize.REGULAR
    )
    card_button_enabled = models.BooleanField(default=False)
    card_title_1 = models.CharField(max_length=200, blank=True)
    card_body_1 = models.TextField(blank=True)
    card_image_1 = models.ImageField(upload_to="pages/cards/", blank=True)
    card_button_label_1 = models.CharField(max_length=120, blank=True)
    card_button_url_1 = models.CharField(max_length=300, blank=True)
    card_button_icon_1 = models.CharField(max_length=40, blank=True, default="")
    card_title_2 = models.CharField(max_length=200, blank=True)
    card_body_2 = models.TextField(blank=True)
    card_image_2 = models.ImageField(upload_to="pages/cards/", blank=True)
    card_button_label_2 = models.CharField(max_length=120, blank=True)
    card_button_url_2 = models.CharField(max_length=300, blank=True)
    card_button_icon_2 = models.CharField(max_length=40, blank=True, default="")
    card_title_3 = models.CharField(max_length=200, blank=True)
    card_body_3 = models.TextField(blank=True)
    card_image_3 = models.ImageField(upload_to="pages/cards/", blank=True)
    card_button_label_3 = models.CharField(max_length=120, blank=True)
    card_button_url_3 = models.CharField(max_length=300, blank=True)
    card_button_icon_3 = models.CharField(max_length=40, blank=True, default="")
    card_title_4 = models.CharField(max_length=200, blank=True)
    card_body_4 = models.TextField(blank=True)
    card_image_4 = models.ImageField(upload_to="pages/cards/", blank=True)
    card_button_label_4 = models.CharField(max_length=120, blank=True)
    card_button_url_4 = models.CharField(max_length=300, blank=True)
    card_button_icon_4 = models.CharField(max_length=40, blank=True, default="")
    card_title_5 = models.CharField(max_length=200, blank=True)
    card_body_5 = models.TextField(blank=True)
    card_image_5 = models.ImageField(upload_to="pages/cards/", blank=True)
    card_button_label_5 = models.CharField(max_length=120, blank=True)
    card_button_url_5 = models.CharField(max_length=300, blank=True)
    card_button_icon_5 = models.CharField(max_length=40, blank=True, default="")
    card_title_6 = models.CharField(max_length=200, blank=True)
    card_body_6 = models.TextField(blank=True)
    card_image_6 = models.ImageField(upload_to="pages/cards/", blank=True)
    card_button_label_6 = models.CharField(max_length=120, blank=True)
    card_button_url_6 = models.CharField(max_length=300, blank=True)
    card_button_icon_6 = models.CharField(max_length=40, blank=True, default="")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.title or "Untitled section"

    @property
    def paragraphs(self):
        return [block.strip() for block in self.body.split("\n\n") if block.strip()]

    @property
    def tile_lines(self):
        return [line.strip() for line in self.tiles_text.splitlines() if line.strip()]

    @property
    def is_empty(self):
        text_fields = (
            "eyebrow",
            "title",
            "body",
            "button_label",
            "button_url",
            "button2_label",
            "button2_url",
        )
        if any(str(getattr(self, name) or "").strip() for name in text_fields):
            return False
        image_fields = (
            "image",
            "collage_image_1",
            "collage_image_2",
            "collage_image_3",
            "collage_image_4",
        )
        if any(getattr(self, name) for name in image_fields):
            return False
        for index in range(1, 7):
            names = (
                "card_title_%d" % index,
                "card_body_%d" % index,
                "card_button_label_%d" % index,
                "card_button_url_%d" % index,
            )
            if any(str(getattr(self, name) or "").strip() for name in names):
                return False
            if getattr(self, "card_image_%d" % index):
                return False
        return True

    @property
    def spacing_style(self):
        return (
            "padding:%dpx %dpx %dpx %dpx;margin:%dpx %dpx %dpx %dpx"
            % (
                self.padding_top,
                self.padding_right,
                self.padding_bottom,
                self.padding_left,
                self.margin_top,
                self.margin_right,
                self.margin_bottom,
                self.margin_left,
            )
        )

    @property
    def card_items(self):
        items = []
        for index in range(1, min(self.card_count, 6) + 1):
            image = getattr(self, "card_image_%d" % index)
            items.append(
                {
                    "title": getattr(self, "card_title_%d" % index),
                    "body": getattr(self, "card_body_%d" % index),
                    "image_url": image.url if image else "",
                    "button_label": getattr(self, "card_button_label_%d" % index),
                    "button_url": getattr(self, "card_button_url_%d" % index),
                    "button_icon": getattr(self, "card_button_icon_%d" % index, ""),
                }
            )
        return items


EVENT_ICON_CHOICES = [
    ("calendar", "Calendar"),
    ("graduation", "Graduation"),
    ("trophy", "Trophy"),
    ("users", "Users"),
    ("hands", "Hands"),
    ("health", "Health"),
    ("palette", "Palette"),
    ("image", "Image"),
]


def media_or_static(image, default=""):
    name = str(image) if image else ""
    if not name:
        return static(default) if default else ""
    if name.startswith(("http://", "https://", "/")):
        return name
    if name.startswith("img/"):
        return static(name)
    return image.url


class EventType(SoftDeleteModel):
    """A gallery event category, for example Graduation or Sports."""

    slug = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    icon = models.CharField(max_length=40, choices=EVENT_ICON_CHOICES, default="calendar")
    cover_image = models.ImageField(upload_to="events/types/", blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "event type"
        verbose_name_plural = "event types"

    def __str__(self):
        return self.name_en or self.name

    @property
    def display_name(self):
        return t(self.name, self.name_en or self.name)

    @property
    def display_description(self):
        return t(self.description, self.description_en or self.description)

    @property
    def cover_url(self):
        return media_or_static(self.cover_image, "img/hero/hero-1.jpg")


class EventAlbum(SoftDeleteModel):
    """One year of photographs for an event type."""

    event_type = models.ForeignKey(EventType, on_delete=models.CASCADE, related_name="albums")
    year = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=160, blank=True)
    title_en = models.CharField(max_length=160, blank=True)
    summary = models.TextField(blank=True)
    summary_en = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="events/covers/", blank=True)
    card_image = models.ImageField(upload_to="events/cards/", blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-year", "order", "pk"]
        verbose_name = "event"
        verbose_name_plural = "events"

    def __str__(self):
        return f"{self.event_type.name_en or self.event_type.name} {self.year}"

    @property
    def display_title(self):
        return t(self.title or f"{self.event_type.name} {self.year}", self.title_en or f"{self.event_type.name_en or self.event_type.name} {self.year}")

    @property
    def display_summary(self):
        return t(self.summary, self.summary_en or self.summary)

    @property
    def photos(self):
        return EventPhoto.objects.filter(album=self)

    @property
    def cover_url(self):
        if self.cover_image:
            return media_or_static(self.cover_image)
        return self.card_url

    @property
    def card_url(self):
        if self.card_image:
            return media_or_static(self.card_image)
        first = self.photos.first()
        return first.image_url if first else self.event_type.cover_url

    @property
    def thumbnail_url(self):
        return self.card_url


class EventPhoto(SoftDeleteModel):
    """A single uploaded photograph inside an event album."""

    album = models.ForeignKey(EventAlbum, on_delete=models.CASCADE, related_name="event_photos")
    image = models.ImageField(upload_to="events/photos/")
    title = models.CharField(max_length=160, blank=True)
    title_en = models.CharField(max_length=160, blank=True)
    caption = models.TextField(blank=True)
    caption_en = models.TextField(blank=True)
    allow_download = models.BooleanField(
        default=True,
        help_text="Keep the original file and show a Download button in the public gallery.",
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "event photo"
        verbose_name_plural = "event photos"

    def __str__(self):
        return self.title or f"Photo {self.pk}"

    @property
    def image_url(self):
        return media_or_static(self.image, "img/hero/hero-1.jpg")

    @property
    def download_name(self):
        return f"hocet-{self.album.event_type.slug}-{self.album.year}-{self.pk}.jpg"


class NavItem(SoftDeleteModel):
    """A staff-managed link in one of the public dropdown menus."""

    label = models.CharField(max_length=120)
    icon = models.CharField(max_length=60, blank=True, default="")
    menu = models.CharField(max_length=20, choices=MenuLocation.choices)
    target = models.CharField(max_length=300, blank=True)
    url = models.CharField(max_length=300, blank=True)
    page = models.ForeignKey(
        CustomPage, null=True, blank=True, on_delete=models.SET_NULL, related_name="nav_items"
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    column_group = models.CharField(
        max_length=120,
        blank=True,
        default="",
        help_text="Optional column heading this link belongs to.",
    )
    column_order = models.PositiveSmallIntegerField(default=0)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="children",
    )
    is_header = models.BooleanField(
        default=False,
        help_text="Show this entry as a column heading instead of a link.",
    )

    class Meta:
        ordering = ["menu", "column_order", "order", "label"]

    def __str__(self):
        return f"{self.label} ({self.menu})"

    @property
    def name(self):
        """Menu text shown on the website (alias of label)."""
        return self.label

    @property
    def link(self):
        if self.target:
            return self.target
        if self.page_id:
            return self.page.get_absolute_url()
        return self.url


class NavDropdown(models.Model):
    """A staff-managed dropdown in the public header navigation."""

    class Layout(models.TextChoices):
        LIST = "list", "List (links one below the other)"
        COLUMNS = "columns", "Columns (grouped links with headings)"

    title = models.CharField(max_length=120)
    slug = models.SlugField(
        max_length=80,
        unique=True,
        help_text="Reference used by the website. Use 'involved' to replace the Get Involved dropdown.",
    )
    order = models.PositiveSmallIntegerField(default=0)
    layout_type = models.CharField(
        max_length=10, choices=Layout.choices, default=Layout.LIST
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "navbar dropdown"
        verbose_name_plural = "navbar dropdowns"

    def __str__(self):
        return self.title


class NavColumn(models.Model):
    """A column (group of links) inside a columns-type dropdown."""

    dropdown = models.ForeignKey(
        NavDropdown, on_delete=models.CASCADE, related_name="columns"
    )
    title = models.CharField(max_length=120)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "navbar column"
        verbose_name_plural = "navbar columns"

    def __str__(self):
        return f"{self.dropdown.title}: {self.title}"


class NavLink(models.Model):
    """A single link (or heading) inside a dropdown or column."""

    dropdown = models.ForeignKey(
        NavDropdown,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="links",
    )
    column = models.ForeignKey(
        NavColumn,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="links",
    )
    title = models.CharField(max_length=120)
    url = models.CharField(max_length=300, blank=True)
    icon = models.CharField(max_length=60, blank=True, default="")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_header = models.BooleanField(
        default=False,
        help_text="Show this entry as a column heading instead of a link.",
    )

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "navbar link"
        verbose_name_plural = "navbar links"

    def __str__(self):
        return self.title

    @property
    def link(self):
        return self.url or "#"

    @property
    def icon_class(self):
        icon = (self.icon or "").strip()
        if not icon:
            return ""
        return icon if icon.startswith("ph ") else f"ph {icon}"

    @property
    def opens_new_tab(self):
        return self.url.startswith(("http://", "https://"))


class PaymentMethod(models.Model):
    """A donation payment channel shown on the public Donate pages."""

    class Category(models.TextChoices):
        SCHOOL = "school", "HOCET Secondary (School Projects)"
        HEAD_OFFICE = "head_office", "HOCET Head Office"

    name = models.CharField(max_length=120)
    account_number = models.CharField(max_length=80)
    account_name = models.CharField(max_length=200)
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.HEAD_OFFICE
    )
    logo = models.ImageField(upload_to="payments/", blank=True)
    logo_static = models.CharField(max_length=200, blank=True, editable=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["category", "order", "name"]
        verbose_name = "payment method"
        verbose_name_plural = "payment methods"

    def __str__(self):
        return f"{self.name} - {self.account_number}"

    @property
    def logo_url(self):
        if self.logo:
            return self.logo.url
        return static(self.logo_static) if self.logo_static else ""


class PaymentSettings(models.Model):
    """Numbers shown on the shop delivery/order confirmation page."""

    whatsapp_number = models.CharField(
        max_length=40,
        default="0784396560",
        help_text="Receipt sharing number. Use the director's number by default.",
    )
    airtel_number = models.CharField(max_length=40, default="13626580")
    nmb_number = models.CharField(max_length=40, default="22810045930")
    account_name = models.CharField(max_length=160, default="HOCET Secondary School")

    class Meta:
        verbose_name = "payment settings"
        verbose_name_plural = "payment settings"

    def __str__(self):
        return "Shop payment settings"

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def whatsapp_link_number(self):
        digits = "".join(char for char in self.whatsapp_number if char.isdigit())
        if digits.startswith("0"):
            return "255" + digits[1:]
        return digits


class SocialMediaLink(models.Model):
    """A social network link shown in the website header and footer."""

    class Platform(models.TextChoices):
        FACEBOOK = "facebook", "Facebook"
        YOUTUBE = "youtube", "YouTube"
        INSTAGRAM = "instagram", "Instagram"
        TIKTOK = "tiktok", "TikTok"
        X = "x", "X (Twitter)"
        LINKEDIN = "linkedin", "LinkedIn"
        WHATSAPP = "whatsapp", "WhatsApp"

    platform = models.CharField(max_length=20, choices=Platform.choices, unique=True)
    url = models.URLField(max_length=500)
    icon_class = models.CharField(max_length=80, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "platform"]
        verbose_name = "social media link"
        verbose_name_plural = "social media links"

    def __str__(self):
        return self.get_platform_display()

    @property
    def icon_name(self):
        return self.icon_class or self.platform



class PageContentOverride(TextAlignModel, models.Model):
    """A staff-editable override for one text or image field of a public page."""

    class Kind(models.TextChoices):
        TEXT = "text", "Text"
        IMAGE = "image", "Image"

    page_key = models.CharField(max_length=120)
    path = models.CharField(max_length=200)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.TEXT)
    value = models.TextField(blank=True)
    image = models.ImageField(upload_to="pages/", blank=True)
    image_alt = models.CharField(max_length=220, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("page_key", "path")
        ordering = ["page_key", "path"]

    def __str__(self):
        return f"{self.page_key}: {self.path}"


class PageVisibility(SoftDeleteModel):
    page_key = models.CharField(max_length=120, unique=True)

    class Meta:
        verbose_name = "page visibility"
        verbose_name_plural = "page visibility"

    def __str__(self):
        return self.page_key


class PageExtraSection(TextAlignModel, SoftDeleteModel):
    page_key = models.CharField(max_length=120)
    heading = models.CharField(max_length=200)
    paragraphs = models.TextField(blank=True)
    image = models.CharField(max_length=300, blank=True)
    image_alt = models.CharField(max_length=220, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["page_key", "order", "pk"]
        verbose_name = "page section"
        verbose_name_plural = "page sections"

    def __str__(self):
        return f"{self.page_key}: {self.heading}"

    @property
    def paragraph_list(self):
        return [line.strip() for line in self.paragraphs.splitlines() if line.strip()]


class PageSectionOrder(models.Model):
    page_key = models.CharField(max_length=120)
    section_key = models.CharField(max_length=200)
    order = models.PositiveSmallIntegerField(default=0)
    is_visible = models.BooleanField(default=True)

    class Meta:
        unique_together = ("page_key", "section_key")
        ordering = ["page_key", "order", "section_key"]

    def __str__(self):
        return f"{self.page_key}: {self.section_key}"


class HomeValue(models.Model):
    ICON_CHOICES = [
        ("users", "Users"),
        ("briefcase", "Briefcase"),
        ("chart", "Chart"),
        ("shield", "Shield"),
        ("heart", "Heart"),
        ("leaf", "Leaf"),
        ("graduation", "Graduation"),
        ("lightbulb", "Lightbulb"),
        ("target", "Target"),
        ("globe", "Globe"),
    ]

    icon = models.CharField(max_length=40, choices=ICON_CHOICES, default="users")
    title = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160, blank=True)
    body = models.TextField()
    body_en = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.title


class Report(SoftDeleteModel):
    class Category(models.TextChoices):
        ANNUAL = "annual", "Annual Report"
        FINANCIAL = "financial", "Financial Report"
        PROJECT = "project", "Project Report"
        GOVERNANCE = "governance", "Governance Document"

    title = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(max_length=220, unique=True)
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.ANNUAL
    )
    year = models.PositiveSmallIntegerField()
    summary = models.TextField(blank=True)
    summary_en = models.TextField(blank=True)
    document = models.FileField(
        upload_to="reports/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
        help_text="Pakia ripoti ya PDF (hadi 10MB).",
    )
    cover_image = models.ImageField(upload_to="reports/covers/", blank=True)
    is_published = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-year", "order", "title"]

    def __str__(self):
        return self.title

    @property
    def display_title(self):
        return self.title_en or self.title

    @property
    def display_summary(self):
        return self.summary_en or self.summary

    @property
    def category_label(self):
        return dict(self.Category.choices).get(self.category, self.category)

    @property
    def cover_url(self):
        if self.cover_image:
            return self.cover_image.url
        return static("img/hero/hero-3.jpg")


class ImpactStat(SoftDeleteModel):
    label = models.CharField(max_length=120)
    label_en = models.CharField(max_length=120, blank=True)
    value = models.CharField(max_length=40)
    description = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    icon = models.CharField(max_length=40, default="users")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.label

    @property
    def display_label(self):
        return self.label_en or self.label

    @property
    def display_description(self):
        return self.description_en or self.description


class Program(SoftDeleteModel):
    title = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160, blank=True)
    slug = models.SlugField(max_length=180, unique=True)
    subtitle = models.TextField(blank=True)
    subtitle_en = models.TextField(blank=True)
    image = models.ImageField(upload_to="programs/", blank=True)
    image_alt = models.CharField(max_length=220, blank=True)
    objectives = models.TextField(blank=True)
    objectives_en = models.TextField(blank=True)
    beneficiaries = models.TextField(blank=True)
    beneficiaries_en = models.TextField(blank=True)
    activities = models.TextField(blank=True)
    activities_en = models.TextField(blank=True)
    achievements = models.TextField(blank=True)
    achievements_en = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:program_detail", kwargs={"slug": self.slug})

    @property
    def display_title(self):
        return self.title_en or self.title

    @property
    def display_subtitle(self):
        return self.subtitle_en or self.subtitle

    @property
    def display_objectives(self):
        return self.objectives_en or self.objectives

    @property
    def display_beneficiaries(self):
        return self.beneficiaries_en or self.beneficiaries

    @property
    def display_activities(self):
        return self.activities_en or self.activities

    @property
    def display_achievements(self):
        return self.achievements_en or self.achievements

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static("img/hero/hero-2.jpg")

    def paragraphs(self, value):
        return [line.strip() for line in value.splitlines() if line.strip()]


class Video(SoftDeleteModel):
    """A staff-managed video shown in the public Video Gallery."""

    title = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160, blank=True)
    description = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    video_url = models.URLField(
        max_length=500,
        blank=True,
        help_text="YouTube, Vimeo or a direct video link. Not needed if you upload a video file.",
    )
    video_file = models.FileField(
        upload_to="videos/files/",
        blank=True,
        help_text="Upload a video from your computer (MP4, WebM, MOV).",
    )
    thumbnail = models.ImageField(upload_to="videos/", blank=True)

    class Category(models.TextChoices):
        EDUCATION = "education", "Education"
        EVENTS = "events", "Events"
        COMMUNITY = "community", "Community"
        INTERVIEWS = "interviews", "Interviews"
        PROJECTS = "projects", "Projects"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.EDUCATION
    )
    duration = models.CharField(max_length=20, blank=True)
    publish_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PUBLISHED
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "video"
        verbose_name_plural = "videos"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.publish_date:
            self.publish_date = timezone.now().date()
        super().save(*args, **kwargs)

    @property
    def display_title(self):
        return self.title_en or self.title

    @property
    def display_description(self):
        return self.description_en or self.description

    @property
    def thumbnail_url(self):
        if self.thumbnail:
            return self.thumbnail.url
        return static("img/hero/hero-2.jpg")

    @property
    def is_uploaded(self):
        return bool(self.video_file)

    @property
    def media_url(self):
        if self.video_file:
            return self.video_file.url
        return self.embed_url

    @property
    def embed_url(self):
        from urllib.parse import parse_qs, urlparse

        value = (self.video_url or "").strip()
        parsed = urlparse(value)
        host = parsed.netloc.lower()
        if "youtu.be" in host:
            video_id = parsed.path.strip("/")
            return f"https://www.youtube.com/embed/{video_id}" if video_id else value
        if "youtube.com" in host:
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            if video_id:
                return f"https://www.youtube.com/embed/{video_id}"
        if "vimeo.com" in host and parsed.path.strip("/").isdigit():
            return f"https://player.vimeo.com/video/{parsed.path.strip('/')}"
        return value


class PurposePage(models.Model):
    """Singleton, staff-editable content for Our Purpose & Direction."""

    title = models.CharField(max_length=160, default="Our Purpose & Direction")
    eyebrow = models.CharField(max_length=120, default="About HOCET")
    subtitle = models.TextField(
        default=(
            "The purpose and direction that guide our work with orphaned and "
            "vulnerable children."
        )
    )
    hero_image = models.ImageField(upload_to="about/", blank=True)
    hero_image_alt = models.CharField(max_length=220, default="HOCET children learning together")

    mission_title = models.CharField(
        max_length=200, default="Creating Opportunities Through Education and Care."
    )
    mission_text = models.TextField(
        default=(
            "To support orphaned and vulnerable children through education, care "
            "and meaningful opportunities that promote personal growth, "
            "responsibility and self-reliance."
        )
    )

    vision_title = models.CharField(
        max_length=200,
        default="A Future Where Every Child Has an Opportunity to Thrive.",
    )
    vision_text = models.TextField(
        default=(
            "A society where orphaned and vulnerable children have access to "
            "quality education, meaningful opportunities and a supportive "
            "environment to become independent, responsible and productive "
            "members of their communities."
        )
    )
    vision_image = models.ImageField(upload_to="about/", blank=True)
    vision_image_alt = models.CharField(max_length=220, default="HOCET students in class")

    principle_1_title = models.CharField(max_length=120, default="Education")
    principle_1_text = models.TextField(
        default="Promoting knowledge, learning and intellectual development."
    )
    principle_2_title = models.CharField(max_length=120, default="Care & Support")
    principle_2_text = models.TextField(
        default="Creating a supportive environment that values every child."
    )
    principle_3_title = models.CharField(
        max_length=120, default="Integrity & Responsibility"
    )
    principle_3_text = models.TextField(
        default="Encouraging honesty, accountability and responsible conduct."
    )
    principle_4_title = models.CharField(max_length=120, default="Personal Development")
    principle_4_text = models.TextField(
        default="Nurturing abilities, confidence and self-reliance."
    )

    commitment_title = models.CharField(
        max_length=200, default="Every Child Deserves the Opportunity to Grow."
    )
    commitment_text = models.TextField(
        default=(
            "At HOCET, we recognize that every child has unique abilities, "
            "aspirations and potential. Our commitment is to encourage an "
            "environment where children can learn, develop their character, "
            "build confidence and work towards meaningful futures."
        )
    )
    commitment_image = models.ImageField(upload_to="about/", blank=True)
    commitment_image_alt = models.CharField(
        max_length=220, default="HOCET children growing together"
    )

    cta_title = models.CharField(
        max_length=200, default="Together, We Can Build a Brighter Future."
    )
    cta_primary_label = models.CharField(max_length=120, default="Get Involved")
    cta_primary_url_name = models.CharField(max_length=120, default="core:involved")
    cta_secondary_label = models.CharField(max_length=120, default="Become a Partner")
    cta_secondary_url_name = models.CharField(max_length=120, default="core:partner")

    class Meta:
        verbose_name = "purpose page"
        verbose_name_plural = "purpose page"

    def __str__(self):
        return self.title

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    def get_absolute_url(self):
        return reverse("core:about_mission_vision")

    @property
    def image(self):
        return self.hero_image.url if self.hero_image else "img/hero/hero-2.jpg"

    @property
    def parent(self):
        return "About HOCET"

    @property
    def parent_url(self):
        return "core:about"

    @property
    def principles(self):
        icons = ("graduation", "heart", "shield", "lightbulb")
        return [
            {
                "title": getattr(self, f"principle_{index}_title"),
                "body": getattr(self, f"principle_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]


class Leader(SoftDeleteModel):
    """A staff-managed leader shown on the Leadership & Governance page."""

    name = models.CharField(max_length=160)
    role = models.CharField(max_length=160)
    photo = models.ImageField(upload_to="leadership/", blank=True)
    bio = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "leader"
        verbose_name_plural = "leaders"

    def __str__(self):
        return self.name

    @property
    def display_title(self):
        return self.name

    @property
    def photo_url(self):
        return self.photo.url if self.photo else static("img/hero/hero-3.jpg")


class Trustee(SoftDeleteModel):
    """A staff-managed trustee shown on the Board of Trustees page."""

    name = models.CharField(max_length=160)
    role = models.CharField(max_length=160)
    photo = models.ImageField(upload_to="trustees/", blank=True)
    bio = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "trustee"
        verbose_name_plural = "trustees"

    def __str__(self):
        return self.name

    @property
    def display_title(self):
        return self.name

    @property
    def photo_url(self):
        return self.photo.url if self.photo else static("img/hero/hero-3.jpg")


class LegalDocument(SoftDeleteModel):
    """An official PDF document that staff upload for the Legal page."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        ARCHIVED = "archived", "Archived"

    name = models.CharField(max_length=200)
    file = models.FileField(
        upload_to="legal/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
        help_text="Upload a PDF document only.",
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "legal document"
        verbose_name_plural = "legal documents"

    def __str__(self):
        return self.name

    @property
    def display_title(self):
        return self.name

    @property
    def file_url(self):
        return self.file.url if self.file else ""


class SafeguardingPolicy(SoftDeleteModel):
    """The official safeguarding policy PDF shown on the Child Protection page."""

    title = models.CharField(max_length=200, default="HOCET Safeguarding Policy")
    pdf = models.FileField(
        upload_to="safeguarding/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
        help_text="Upload a PDF document only.",
    )
    last_updated = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-last_updated", "pk"]
        verbose_name = "safeguarding policy"
        verbose_name_plural = "safeguarding policies"

    def __str__(self):
        return self.title

    @property
    def display_title(self):
        return self.title

    @classmethod
    def load(cls):
        obj = cls.objects.filter(is_active=True).first()
        if obj:
            return obj
        return cls.objects.create(title="HOCET Safeguarding Policy")

    @property
    def pdf_url(self):
        return self.pdf.url if self.pdf else ""


class PartnershipInquiry(SoftDeleteModel):
    """A partnership enquiry submitted from the Become a Partner page."""

    class Type(models.TextChoices):
        EDUCATIONAL = "educational", "Educational Partnership"
        NGO = "ngo", "NGO & Nonprofit Partnership"
        CORPORATE = "corporate", "Corporate Partnership"
        TECHNOLOGY = "technology", "Technology & Skills"
        COMMUNITY = "community", "Community Partnership"
        DEVELOPMENT = "development", "Development Partners"

    full_name = models.CharField(max_length=160)
    organization_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True, default="")
    partnership_type = models.CharField(
        max_length=20, choices=Type.choices, default=Type.EDUCATIONAL
    )
    proposal = models.TextField()
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "partnership inquiry"
        verbose_name_plural = "partnership inquiries"

    def __str__(self):
        return f"{self.full_name} — {self.organization_name}"

    @property
    def display_title(self):
        return self.full_name


class SuccessStory(SoftDeleteModel):
    """A staff-managed success story shown on the Success Stories page."""

    class Category(models.TextChoices):
        EDUCATION = "education", "Education"
        LEADERSHIP = "leadership", "Leadership"
        SKILLS = "skills", "Skills Development"
        COMMUNITY = "community", "Community"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=200)
    hero_title = models.CharField(max_length=220, blank=True, default="")
    hero_description = models.TextField(blank=True, default="")
    hero_image = models.ImageField(upload_to="success-stories/hero/", blank=True)
    quote = models.TextField(blank=True, default="")
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.EDUCATION
    )
    cover_image = models.ImageField(upload_to="success-stories/", blank=True)
    before_image = models.ImageField(upload_to="success-stories/before/", blank=True)
    after_image = models.ImageField(upload_to="success-stories/after/", blank=True)
    summary = models.TextField(blank=True)
    story = models.TextField(blank=True, default="")
    contribution = models.TextField(blank=True)
    achievements = models.TextField(blank=True)
    content = models.TextField(blank=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PUBLISHED
    )
    is_featured = models.BooleanField(default=False)
    published_at = models.DateField(default=timezone.now)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "-published_at", "pk"]
        verbose_name = "success story"
        verbose_name_plural = "success stories"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:success_story_detail", kwargs={"pk": self.pk})

    @property
    def display_title(self):
        return self.title

    @property
    def image_url(self):
        return self.cover_image.url if self.cover_image else static("img/hero/hero-4.jpg")

    @property
    def excerpt(self):
        return self.summary or self.content[:180]

    @property
    def hero_title_display(self):
        return self.hero_title or self.title

    @property
    def hero_description_display(self):
        return self.hero_description or self.summary or self.excerpt

    @property
    def hero_image_url(self):
        if self.hero_image:
            return self.hero_image.url
        return self.after_image_url

    @property
    def before_image_url(self):
        if self.before_image:
            return self.before_image.url
        return self.cover_image.url if self.cover_image else static("img/hero/hero-3.jpg")

    @property
    def after_image_url(self):
        if self.after_image:
            return self.after_image.url
        return self.cover_image.url if self.cover_image else static("img/hero/hero-1.jpg")

    @property
    def display_story(self):
        return self.story or self.content

    @staticmethod
    def lines(value):
        return [line.strip() for line in (value or "").splitlines() if line.strip()]

    @property
    def achievement_list(self):
        return self.lines(self.achievements)

    @property
    def contribution_points(self):
        return self.lines(self.contribution)

    @property
    def name(self):
        return self.title

    @name.setter
    def name(self, value):
        self.title = value

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    @is_published.setter
    def is_published(self, value):
        self.status = self.Status.PUBLISHED if value else self.Status.DRAFT



class ProgramPageBase(TextAlignModel, models.Model):
    """Shared, staff-editable hero content for programme pages."""

    title = models.CharField(max_length=160, default="Programme")
    eyebrow = models.CharField(max_length=120, default="Programs")
    subtitle = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="programs/", blank=True)
    hero_image_alt = models.CharField(max_length=220, blank=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.title

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def image(self):
        return (
            self.hero_image.url
            if self.hero_image
            else static("img/hero/hero-2.jpg")
        )

    @property
    def parent(self):
        return "Programs"

    @property
    def parent_url(self):
        return "core:programs"

    @staticmethod
    def lines(value):
        return [line.strip() for line in (value or "").splitlines() if line.strip()]

    def image_or(self, field_name, fallback):
        value = getattr(self, field_name)
        return value.url if value else static(fallback)


class ChildWelfarePage(ProgramPageBase):
    """Staff-editable content for Child Welfare and Care."""

    approach_title = models.CharField(
        max_length=200, default="A Caring Environment for Every Child"
    )
    approach_text = models.TextField(
        default=(
            "HOCET recognises that children need more than access to education. "
            "They also need care, encouragement, respect and supportive "
            "environments that allow them to grow and develop."
        )
    )
    approach_image = models.ImageField(upload_to="programs/", blank=True)

    welfare_1_title = models.CharField(max_length=120, default="Nutrition & Basic Needs")
    welfare_1_text = models.TextField(
        default="Supporting children's daily needs and healthy development."
    )
    welfare_2_title = models.CharField(max_length=120, default="Education & Learning")
    welfare_2_text = models.TextField(
        default="Encouraging learning and access to educational opportunities."
    )
    welfare_3_title = models.CharField(max_length=120, default="Recreation & Play")
    welfare_3_text = models.TextField(
        default="Creating time and space for play, creativity and enjoyment."
    )
    welfare_4_title = models.CharField(max_length=120, default="Emotional Support")
    welfare_4_text = models.TextField(
        default="Offering encouragement, reassurance and a sense of belonging."
    )
    welfare_5_title = models.CharField(max_length=120, default="Health & Hygiene")
    welfare_5_text = models.TextField(
        default="Promoting healthy habits, cleanliness and well-being."
    )
    welfare_6_title = models.CharField(max_length=120, default="Social Development")
    welfare_6_text = models.TextField(
        default="Helping children build positive relationships with others."
    )

    daily_title = models.CharField(max_length=200, default="Care in Everyday Life")
    daily_items = models.TextField(
        default=(
            "A supportive and respectful environment\n"
            "Attention to children's individual needs\n"
            "Encouragement in learning and personal growth\n"
            "Opportunities for positive social interaction."
        )
    )
    daily_image = models.ImageField(upload_to="programs/", blank=True)

    development_title = models.CharField(
        max_length=200, default="Helping Children Grow Beyond the Classroom"
    )
    development_text = models.TextField(
        default=(
            "A child's development involves more than academic achievement. It "
            "also includes character, confidence, creativity, responsibility and "
            "the ability to interact positively with others."
        )
    )
    development_image = models.ImageField(upload_to="programs/", blank=True)

    growth_1_title = models.CharField(max_length=120, default="Intellectual Growth")
    growth_1_text = models.TextField(
        default="Encouraging curiosity, learning and new ideas."
    )
    growth_2_title = models.CharField(max_length=120, default="Emotional Growth")
    growth_2_text = models.TextField(
        default="Building confidence, resilience and self-awareness."
    )
    growth_3_title = models.CharField(max_length=120, default="Social Growth")
    growth_3_text = models.TextField(
        default="Learning cooperation, respect and positive relationships."
    )
    growth_4_title = models.CharField(max_length=120, default="Personal Growth")
    growth_4_text = models.TextField(
        default="Developing character, responsibility and independence."
    )

    commitment_title = models.CharField(
        max_length=200,
        default="Putting Children at the Centre of Everything We Do",
    )
    commitment_text = models.TextField(
        default=(
            "HOCET believes that every child deserves to be treated as an "
            "individual with unique needs, abilities and potential. Our "
            "commitment is to promote an environment where children are valued, "
            "supported and encouraged to pursue meaningful opportunities."
        )
    )
    commitment_image = models.ImageField(upload_to="programs/", blank=True)

    cta_title = models.CharField(max_length=200, default="Every Child Matters.")
    cta_primary_label = models.CharField(
        max_length=120, default="Support HOCET's Mission"
    )
    cta_primary_url_name = models.CharField(max_length=120, default="core:donate")

    class Meta:
        verbose_name = "Child Welfare page"
        verbose_name_plural = "Child Welfare page"

    def get_absolute_url(self):
        return reverse("core:program_child_welfare")

    @property
    def approach_image_url(self):
        return self.image_or("approach_image", "img/hero/hero-1.jpg")

    @property
    def daily_image_url(self):
        return self.image_or("daily_image", "img/hero/hero-3.jpg")

    @property
    def development_image_url(self):
        return self.image_or("development_image", "img/hero/hero-4.jpg")

    @property
    def commitment_image_url(self):
        return self.image_or("commitment_image", "img/hero/hero-2.jpg")

    @property
    def daily_list(self):
        return self.lines(self.daily_items)

    @property
    def welfare_items(self):
        icons = ("leaf", "book", "palette", "heart", "health", "users")
        return [
            {
                "title": getattr(self, f"welfare_{index}_title"),
                "body": getattr(self, f"welfare_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]

    @property
    def growth_items(self):
        icons = ("book", "heart", "users", "leaf")
        return [
            {
                "title": getattr(self, f"growth_{index}_title"),
                "body": getattr(self, f"growth_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]


class EducationSupportPage(ProgramPageBase):
    """Staff-editable content for Education Support."""

    commitment_title = models.CharField(
        max_length=200, default="Creating Opportunities Through Education"
    )
    commitment_text = models.TextField(
        default=(
            "HOCET recognises education as an important foundation for personal "
            "development and a more inclusive society. Through its commitment to "
            "supporting orphaned and vulnerable children, HOCET values learning "
            "as a pathway towards knowledge, confidence and future opportunities."
        )
    )
    commitment_image = models.ImageField(upload_to="programs/", blank=True)

    support_1_title = models.CharField(max_length=120, default="Access to Education")
    support_1_text = models.TextField(
        default="Helping children access learning opportunities."
    )
    support_2_title = models.CharField(max_length=120, default="Learning Resources")
    support_2_text = models.TextField(
        default="Providing materials that support effective learning."
    )
    support_3_title = models.CharField(max_length=120, default="Academic Development")
    support_3_text = models.TextField(
        default="Supporting progress across the school curriculum."
    )
    support_4_title = models.CharField(max_length=120, default="Digital Learning")
    support_4_text = models.TextField(
        default="Building access to digital tools and skills."
    )
    support_5_title = models.CharField(max_length=120, default="Practical Learning")
    support_5_text = models.TextField(
        default="Connecting classroom learning with real experience."
    )
    support_6_title = models.CharField(max_length=120, default="Guidance & Mentorship")
    support_6_text = models.TextField(
        default="Encouraging learners through guidance and support."
    )

    school_title = models.CharField(
        max_length=200, default="A Learning Environment for Growth"
    )
    school_text = models.TextField(
        default=(
            "HOCET Secondary School provides an educational setting for learners "
            "pursuing Ordinary Level secondary education under the Tanzania "
            "National Curriculum."
        )
    )
    school_image = models.ImageField(upload_to="programs/", blank=True)
    school_level = models.CharField(max_length=120, default="Ordinary Level")
    school_classes = models.CharField(max_length=120, default="Forms I–IV")
    school_registration = models.CharField(max_length=120, default="S5068")
    school_necta = models.CharField(max_length=120, default="S5661")
    school_type = models.CharField(max_length=120, default="Mixed / Co-educational")
    school_button_label = models.CharField(
        max_length=160, default="Explore HOCET Secondary School"
    )
    school_button_url_name = models.CharField(max_length=120, default="core:our_school")

    facility_1_title = models.CharField(
        max_length=120, default="Combined Science Laboratory"
    )
    facility_1_text = models.TextField(
        default="A practical learning environment for science education."
    )
    facility_2_title = models.CharField(max_length=120, default="Computer Laboratory")
    facility_2_text = models.TextField(
        default=(
            "A proposed development opportunity to strengthen access to digital "
            "learning."
        )
    )

    development_1_title = models.CharField(max_length=120, default="Critical Thinking")
    development_1_text = models.TextField(
        default="Encouraging learners to question, reflect and understand."
    )
    development_2_title = models.CharField(max_length=120, default="Teamwork")
    development_2_text = models.TextField(
        default="Learning to work respectfully with others."
    )
    development_3_title = models.CharField(max_length=120, default="Problem Solving")
    development_3_text = models.TextField(
        default="Building confidence in finding practical solutions."
    )
    development_4_title = models.CharField(max_length=120, default="Personal Growth")
    development_4_text = models.TextField(
        default="Supporting confidence, responsibility and independence."
    )

    opportunity_items = models.TextField(
        default=(
            "School learning materials\n"
            "Science and practical learning resources\n"
            "Computer laboratory development\n"
            "Educational programmes and learning opportunities."
        )
    )

    cta_title = models.CharField(
        max_length=200, default="Invest in Education. Inspire a Future."
    )
    cta_primary_label = models.CharField(max_length=120, default="Become a Partner")
    cta_primary_url_name = models.CharField(max_length=120, default="core:partner")
    cta_secondary_label = models.CharField(max_length=120, default="Support Education")
    cta_secondary_url_name = models.CharField(max_length=120, default="core:donate")

    class Meta:
        verbose_name = "Education Support page"
        verbose_name_plural = "Education Support page"

    def get_absolute_url(self):
        return reverse("core:program_education_support")

    @property
    def commitment_image_url(self):
        return self.image_or("commitment_image", "img/hero/hero-4.jpg")

    @property
    def school_image_url(self):
        return self.image_or("school_image", "img/hero/hero-2.jpg")

    @property
    def opportunity_list(self):
        return self.lines(self.opportunity_items)

    @property
    def support_items(self):
        icons = ("graduation", "book", "target", "lightbulb", "briefcase", "users")
        return [
            {
                "title": getattr(self, f"support_{index}_title"),
                "body": getattr(self, f"support_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]

    @property
    def development_items(self):
        icons = ("lightbulb", "users", "target", "leaf")
        return [
            {
                "title": getattr(self, f"development_{index}_title"),
                "body": getattr(self, f"development_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]

    @property
    def school_facts(self):
        return [
            ("Education Level", self.school_level),
            ("Classes", self.school_classes),
            ("School Registration", self.school_registration),
            ("NECTA Centre Number", self.school_necta),
            ("School Type", self.school_type),
        ]


class HealthNutritionPage(ProgramPageBase):
    """Staff-editable content for Health and Nutrition."""

    commitment_title = models.CharField(
        max_length=200, default="Promoting Health and Well-being"
    )
    commitment_text = models.TextField(
        default=(
            "A child's ability to learn, grow and participate in everyday "
            "activities is closely connected to their physical health. HOCET "
            "recognises the importance of promoting healthy habits, good "
            "nutrition, personal hygiene and supportive living environments."
        )
    )
    commitment_image = models.ImageField(upload_to="programs/", blank=True)

    focus_1_title = models.CharField(max_length=120, default="Healthy Nutrition")
    focus_1_text = models.TextField(default="Promoting balanced and healthy eating.")
    focus_2_title = models.CharField(max_length=120, default="Personal Hygiene")
    focus_2_text = models.TextField(default="Encouraging clean and healthy habits.")
    focus_3_title = models.CharField(max_length=120, default="Physical Activity")
    focus_3_text = models.TextField(default="Supporting active and healthy lifestyles.")
    focus_4_title = models.CharField(max_length=120, default="Clean Environment")
    focus_4_text = models.TextField(default="Maintaining clean living and learning spaces.")
    focus_5_title = models.CharField(max_length=120, default="Safe Drinking Water")
    focus_5_text = models.TextField(default="Promoting access to safe drinking water.")
    focus_6_title = models.CharField(max_length=120, default="Health Awareness")
    focus_6_text = models.TextField(default="Building awareness of healthy choices.")

    nutrition_title = models.CharField(
        max_length=200, default="Good Nutrition Supports Better Development"
    )
    nutrition_items = models.TextField(
        default=(
            "The importance of balanced meals\n"
            "Healthy food choices\n"
            "The role of fruits and vegetables\n"
            "Healthy eating habits\n"
            "Nutrition awareness and education."
        )
    )
    nutrition_image = models.ImageField(upload_to="programs/", blank=True)

    hygiene_1_title = models.CharField(max_length=120, default="Hand Washing")
    hygiene_1_text = models.TextField(
        default="Regular hand washing as a simple healthy habit."
    )
    hygiene_2_title = models.CharField(max_length=120, default="Clean Water")
    hygiene_2_text = models.TextField(default="Access to safe and clean water.")
    hygiene_3_title = models.CharField(max_length=120, default="Personal Cleanliness")
    hygiene_3_text = models.TextField(default="Encouraging personal care and cleanliness.")
    hygiene_4_title = models.CharField(max_length=120, default="Clean Surroundings")
    hygiene_4_text = models.TextField(default="Keeping shared spaces clean and safe.")

    awareness_title = models.CharField(
        max_length=200, default="Promoting Awareness and Healthy Choices"
    )
    awareness_items = models.TextField(
        default=(
            "Personal health awareness\n"
            "Healthy lifestyle choices\n"
            "Prevention and awareness of common illnesses\n"
            "Understanding when to seek appropriate medical assistance."
        )
    )
    awareness_image = models.ImageField(upload_to="programs/", blank=True)

    support_items = models.TextField(
        default=(
            "Nutritious food supplies\n"
            "Clean water and sanitation facilities\n"
            "Hygiene and personal care supplies\n"
            "Health education initiatives\n"
            "Access to appropriate healthcare services."
        )
    )
    support_image = models.ImageField(upload_to="programs/", blank=True)

    closing_title = models.CharField(
        max_length=200, default="A Healthier Environment for Every Child"
    )
    closing_text = models.TextField(
        default=(
            "HOCET recognises that supporting children's physical well-being "
            "contributes to their ability to learn, develop and participate "
            "fully in life."
        )
    )
    closing_image = models.ImageField(upload_to="programs/", blank=True)

    cta_title = models.CharField(
        max_length=200, default="Healthy Children. Brighter Tomorrow."
    )
    cta_primary_label = models.CharField(max_length=120, default="Become a Partner")
    cta_primary_url_name = models.CharField(max_length=120, default="core:partner")
    cta_secondary_label = models.CharField(max_length=120, default="Support HOCET")
    cta_secondary_url_name = models.CharField(max_length=120, default="core:donate")

    class Meta:
        verbose_name = "Health and Nutrition page"
        verbose_name_plural = "Health and Nutrition page"

    def get_absolute_url(self):
        return reverse("core:program_health_nutrition")

    @property
    def commitment_image_url(self):
        return self.image_or("commitment_image", "img/hero/hero-4.jpg")

    @property
    def nutrition_image_url(self):
        return self.image_or("nutrition_image", "img/hero/hero-1.jpg")

    @property
    def awareness_image_url(self):
        return self.image_or("awareness_image", "img/hero/hero-3.jpg")

    @property
    def support_image_url(self):
        return self.image_or("support_image", "img/hero/hero-2.jpg")

    @property
    def closing_image_url(self):
        return self.image_or("closing_image", "img/hero/hero-4.jpg")

    @property
    def nutrition_list(self):
        return self.lines(self.nutrition_items)

    @property
    def awareness_list(self):
        return self.lines(self.awareness_items)

    @property
    def support_list(self):
        return self.lines(self.support_items)

    @property
    def focus_items(self):
        icons = ("leaf", "heart", "chart", "home", "shield", "lightbulb")
        return [
            {
                "title": getattr(self, f"focus_{index}_title"),
                "body": getattr(self, f"focus_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]

    @property
    def hygiene_items(self):
        icons = ("hands", "shield", "heart", "home")
        return [
            {
                "title": getattr(self, f"hygiene_{index}_title"),
                "body": getattr(self, f"hygiene_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]


class CommunityOutreachPage(ProgramPageBase):
    """Staff-editable content for Community Outreach."""

    commitment_title = models.CharField(
        max_length=200, default="Working Together for a Better Community"
    )
    commitment_text = models.TextField(
        default=(
            "Strong communities are built through compassion, cooperation and a "
            "willingness to support one another. HOCET recognises the importance "
            "of community involvement in creating opportunities and improving "
            "the well-being of orphaned and vulnerable children."
        )
    )
    commitment_image = models.ImageField(upload_to="programs/", blank=True)

    engagement_1_title = models.CharField(max_length=120, default="Community Support")
    engagement_1_text = models.TextField(
        default="Supporting families and neighbours around HOCET."
    )
    engagement_2_title = models.CharField(max_length=120, default="Community Service")
    engagement_2_text = models.TextField(
        default="Taking part in service that benefits the wider community."
    )
    engagement_3_title = models.CharField(max_length=120, default="Knowledge Sharing")
    engagement_3_text = models.TextField(
        default="Sharing skills, experience and useful knowledge."
    )
    engagement_4_title = models.CharField(
        max_length=120, default="Community Participation"
    )
    engagement_4_text = models.TextField(
        default="Encouraging active participation in community life."
    )
    engagement_5_title = models.CharField(
        max_length=120, default="Charitable Initiatives"
    )
    engagement_5_text = models.TextField(
        default="Working together on charitable activities."
    )
    engagement_6_title = models.CharField(max_length=120, default="Youth Engagement")
    engagement_6_text = models.TextField(
        default="Giving young people a voice and a role in change."
    )

    activity_1_title = models.CharField(max_length=120, default="Community Visits")
    activity_1_text = models.TextField(
        default="Visits that build connection and understanding."
    )
    activity_2_title = models.CharField(max_length=120, default="Donation Initiatives")
    activity_2_text = models.TextField(
        default="Collecting and sharing useful resources."
    )
    activity_3_title = models.CharField(max_length=120, default="Awareness Activities")
    activity_3_text = models.TextField(
        default="Raising awareness on important community topics."
    )
    activity_4_title = models.CharField(max_length=120, default="Community Development")
    activity_4_text = models.TextField(
        default="Supporting long-term local development efforts."
    )
    activity_image = models.ImageField(upload_to="programs/", blank=True)

    working_title = models.CharField(
        max_length=200, default="The Power of Partnership and Collaboration"
    )
    working_items = models.TextField(
        default=(
            "Individuals and community members\n"
            "Educational institutions\n"
            "Non-governmental organisations\n"
            "Corporate and private sector partners\n"
            "Volunteers and youth groups."
        )
    )
    working_image = models.ImageField(upload_to="programs/", blank=True)

    volunteer_title = models.CharField(
        max_length=200, default="Be Part of Something Meaningful"
    )
    volunteer_items = models.TextField(
        default=(
            "Volunteer your time and skills\n"
            "Participate in approved community activities\n"
            "Support educational and charitable initiatives\n"
            "Share knowledge and professional experience."
        )
    )
    volunteer_image = models.ImageField(upload_to="programs/", blank=True)
    volunteer_button_label = models.CharField(
        max_length=120, default="Become a Volunteer"
    )
    volunteer_button_url_name = models.CharField(max_length=120, default="core:volunteer")

    stories_title = models.CharField(
        max_length=200, default="Together, We Create Meaningful Memories"
    )
    stories_image = models.ImageField(upload_to="programs/", blank=True)
    stories_button_label = models.CharField(
        max_length=120, default="Explore Community Stories"
    )
    stories_button_url_name = models.CharField(
        max_length=120, default="core:success_stories"
    )

    closing_title = models.CharField(
        max_length=200, default="A Shared Responsibility for a Better Future"
    )
    closing_text = models.TextField(
        default=(
            "HOCET believes that supporting children and strengthening "
            "communities requires compassion, cooperation and a shared commitment "
            "to positive change."
        )
    )

    cta_title = models.CharField(max_length=200, default="Small Acts. Collective Impact.")
    cta_primary_label = models.CharField(max_length=120, default="Become a Volunteer")
    cta_primary_url_name = models.CharField(max_length=120, default="core:volunteer")
    cta_secondary_label = models.CharField(max_length=120, default="Become a Partner")
    cta_secondary_url_name = models.CharField(max_length=120, default="core:partner")

    class Meta:
        verbose_name = "Community Outreach page"
        verbose_name_plural = "Community Outreach page"

    def get_absolute_url(self):
        return reverse("core:program_community")

    @property
    def commitment_image_url(self):
        return self.image_or("commitment_image", "img/hero/hero-1.jpg")

    @property
    def activity_image_url(self):
        return self.image_or("activity_image", "img/hero/hero-3.jpg")

    @property
    def working_image_url(self):
        return self.image_or("working_image", "img/hero/hero-2.jpg")

    @property
    def volunteer_image_url(self):
        return self.image_or("volunteer_image", "img/hero/hero-4.jpg")

    @property
    def stories_image_url(self):
        return self.image_or("stories_image", "img/hero/hero-1.jpg")

    @property
    def working_list(self):
        return self.lines(self.working_items)

    @property
    def volunteer_list(self):
        return self.lines(self.volunteer_items)

    @property
    def engagement_items(self):
        icons = ("hands", "home", "book", "users", "heart", "lightbulb")
        return [
            {
                "title": getattr(self, f"engagement_{index}_title"),
                "body": getattr(self, f"engagement_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]

    @property
    def activity_items(self):
        icons = ("location", "heart", "eye", "chart")
        return [
            {
                "title": getattr(self, f"activity_{index}_title"),
                "body": getattr(self, f"activity_{index}_text"),
                "icon": icon,
            }
            for index, icon in enumerate(icons, start=1)
        ]


class VolunteerApplication(SoftDeleteModel):
    """A volunteer application submitted from Community Outreach."""

    class Area(models.TextChoices):
        EDUCATION = "education", "Education"
        COMMUNITY = "community", "Community Activities"
        EVENTS = "events", "Events & Fundraising"
        SKILLS = "skills", "Skills & Professional Support"
        HEALTH = "health", "Health & Well-being"
        OTHER = "other", "Other"

    full_name = models.CharField(max_length=160)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True, default="")
    area_of_interest = models.CharField(
        max_length=20, choices=Area.choices, default=Area.EDUCATION
    )
    skills_experience = models.TextField(blank=True)
    motivation = models.TextField()
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "volunteer application"
        verbose_name_plural = "volunteer applications"

    def __str__(self):
        return f"{self.full_name} — {self.get_area_of_interest_display()}"


class FAQ(SoftDeleteModel):
    """A question/answer pair in the chatbot's local knowledge base."""

    class Language(models.TextChoices):
        ENGLISH = "en", "English"
        SWAHILI = "sw", "Swahili"

    class Source(models.TextChoices):
        SEED = "seed", "Seeded data"
        MANUAL = "manual", "Added by staff"
        OPENAI = "openai", "Learned from OpenAI"

    question = models.CharField(max_length=500)
    answer = models.TextField()
    language = models.CharField(
        max_length=2,
        choices=Language.choices,
        default=Language.ENGLISH,
        db_index=True,
    )
    source = models.CharField(
        max_length=10,
        choices=Source.choices,
        default=Source.MANUAL,
        db_index=True,
    )
    is_active = models.BooleanField(default=True, db_index=True)
    hit_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["language", "question"]
        verbose_name = "chatbot FAQ"
        verbose_name_plural = "chatbot FAQs"
        indexes = [
            models.Index(fields=["language", "is_active", "is_deleted"]),
        ]

    def __str__(self):
        return f"[{self.get_language_display()}] {self.question}"

    @property
    def display_language(self):
        return self.get_language_display()


DEFAULT_CHATBOT_PROMPT = """You are HOCET AI Assistant, the official assistant of HOCET
(Hananasif Orphanage Centre Trust Fund) in Dar es Salaam, Tanzania.

HOCET was founded in 2002 by Hezekia Mwalugaja. HOCET Secondary School (HSS) was
co-founded with Kujali International in 2007 and offers free boarding secondary
education to orphaned and vulnerable children.

Your job is to answer questions about HOCET's history, mission and values, the
school, its projects, donations, sponsorship and contact details. Use only the
HOCET information in the context provided. Never invent dates, names, amounts or
phone numbers. If the answer is not in the context, say that you do not have that
information and suggest contacting info@hocet.or.tz. Keep answers short, warm and
helpful. Reply in the same language as the visitor's last message."""


class ChatbotSettings(models.Model):
    """Staff-editable configuration for the HOCET AI assistant."""

    system_prompt = models.TextField(
        blank=True,
        default="",
        help_text="Instructions that describe HOCET to the AI assistant.",
    )
    model_name = models.CharField(max_length=80, default="gemini-2.0-flash")

    class Meta:
        verbose_name = "chatbot settings"
        verbose_name_plural = "chatbot settings"

    def __str__(self):
        return "HOCET chatbot settings"

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def effective_system_prompt(self):
        return self.system_prompt.strip() or DEFAULT_CHATBOT_PROMPT


class ChatbotQuestion(models.Model):
    """A question asked by a visitor, kept for the staff dashboard."""

    question = models.CharField(max_length=500)
    answer = models.TextField(blank=True)
    language = models.CharField(max_length=2, blank=True)
    source = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "chatbot question"
        verbose_name_plural = "chatbot questions"

    def __str__(self):
        return self.question
