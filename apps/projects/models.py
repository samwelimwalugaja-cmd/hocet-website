import uuid

from django.db import models
from django.urls import reverse

from apps.core.models import SoftDeleteModel, TextAlignModel, TimeStampedModel


class Project(TextAlignModel, SoftDeleteModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    title = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160, blank=True)
    slug = models.SlugField(max_length=180, unique=True)
    summary = models.TextField()
    summary_en = models.TextField(blank=True)
    description = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    target_amount = models.PositiveIntegerField(help_text="Target amount in TZS")
    raised_amount = models.PositiveIntegerField(default=0, help_text="Raised amount in TZS")
    cover_image = models.ImageField(
        upload_to="projects/",
        blank=True,
        default="img/hero/hero-1.jpg",
        help_text="Pakia picha ya mradi (1920x1080 au 800x600, hadi 2MB).",
    )
    is_featured = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "project"
        verbose_name_plural = "projects"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("projects:donate", kwargs={"slug": self.slug})

    @property
    def cover_image_url(self):
        name = str(self.cover_image)
        if not name:
            return ""
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            from django.templatetags.static import static

            return static(name)
        return self.cover_image.url

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    @property
    def is_completed(self):
        return self.status == self.Status.COMPLETED

    @property
    def status_label(self):
        if self.status == self.Status.ACTIVE:
            return "Active"
        return "Completed"

    @property
    def display_title(self):
        return self.title_en or self.title

    @property
    def display_summary(self):
        return self.summary_en or self.summary

    @property
    def display_description(self):
        return self.description_en or self.description

    @property
    def progress_percent(self):
        if not self.target_amount:
            return 0
        return min(100, round((self.raised_amount / self.target_amount) * 100))

    @property
    def target_display(self):
        return "{:,}".format(self.target_amount)

    @property
    def raised_display(self):
        return "{:,}".format(self.raised_amount)


class DonationPledge(SoftDeleteModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    class PaymentMethod(models.TextChoices):
        MOBILE_MONEY = "mobile_money", "Mobile Money"
        CARD = "card", "Card"

    class MobileNetwork(models.TextChoices):
        MPESA = "mpesa", "M-Pesa"
        TIGO = "tigo", "Tigo Pesa"
        AIRTEL = "airtel", "Airtel Money"
        HALOPESA = "halopesa", "Halopesa"

    class RecurringInterval(models.TextChoices):
        WEEKLY = "weekly", "Weekly"
        MONTHLY = "monthly", "Monthly"
        QUARTERLY = "quarterly", "Quarterly"
        BIANNUAL = "biannual", "Bi-annually"
        YEARLY = "yearly", "Annually"

    class SubscriptionStatus(models.TextChoices):
        NONE = "none", "Not recurring"
        PENDING = "pending", "Pending activation"
        ACTIVE = "active", "Active"
        CANCELLED = "cancelled", "Cancelled"

    project = models.ForeignKey(Project, on_delete=models.PROTECT, related_name="pledges")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    amount = models.PositiveIntegerField(help_text="Donation amount in TZS")
    message = models.TextField(blank=True)
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    child_slug = models.SlugField(max_length=120, blank=True)
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.MOBILE_MONEY,
    )
    mobile_network = models.CharField(
        max_length=20,
        choices=MobileNetwork.choices,
        blank=True,
    )
    payment_reference = models.CharField(max_length=120, blank=True)
    is_recurring = models.BooleanField(default=False)
    recurring_interval = models.CharField(
        max_length=12,
        choices=RecurringInterval.choices,
        blank=True,
    )
    subscription_status = models.CharField(
        max_length=12,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.NONE,
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "donation pledge"
        verbose_name_plural = "donation pledges"

    def __str__(self):
        return f"{self.name} — {self.project.title} ({self.amount:,} TZS)"

    def save(self, *args, **kwargs):
        if self.is_recurring:
            if not self.recurring_interval:
                self.recurring_interval = self.RecurringInterval.MONTHLY
            if self.subscription_status == self.SubscriptionStatus.NONE:
                self.subscription_status = self.SubscriptionStatus.PENDING
        else:
            self.recurring_interval = ""
            self.subscription_status = self.SubscriptionStatus.NONE
            self.cancelled_at = None
        super().save(*args, **kwargs)

    @property
    def amount_display(self):
        return "{:,}".format(self.amount)

    @property
    def is_subscription_active(self):
        return (
            self.is_recurring
            and self.subscription_status != self.SubscriptionStatus.CANCELLED
        )
