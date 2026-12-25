from django.db import models
from django.templatetags.static import static
from django.urls import reverse

from apps.core.models import SoftDeleteModel


class Child(SoftDeleteModel):
    full_name = models.CharField(max_length=160)
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=120, unique=True)
    age = models.PositiveSmallIntegerField(default=0)
    class_level = models.CharField(max_length=100, blank=True)
    school = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=160, blank=True)
    joined_year = models.CharField(max_length=20, blank=True)
    card_summary = models.TextField(blank=True)
    quote = models.TextField(blank=True)
    dream = models.CharField(max_length=160, blank=True)
    story = models.TextField(blank=True)
    story_en = models.TextField(blank=True)
    needs = models.TextField(blank=True)
    amount_needed = models.PositiveIntegerField(null=True, blank=True)
    photo = models.ImageField(upload_to="children/", blank=True)
    before_photo = models.ImageField(upload_to="children/", blank=True)
    after_photo = models.ImageField(upload_to="children/", blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "full_name"]
        verbose_name = "sponsored child"
        verbose_name_plural = "sponsored children"

    def __str__(self):
        return self.full_name

    def get_absolute_url(self):
        return reverse("core:sponsor_child_detail", kwargs={"child_slug": self.slug})

    @property
    def initial(self):
        return (self.name or self.full_name)[:1].upper()

    def _image_url(self, field):
        name = str(field)
        if not name:
            return ""
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            url = static(name)
            return url if url.startswith("/") else f"/{url}"
        return field.url

    @property
    def before_photo_url(self):
        return self._image_url(self.before_photo)

    @property
    def after_photo_url(self):
        return self._image_url(self.after_photo)

    @property
    def photo_url(self):
        return self._image_url(self.photo) or self.after_photo_url or self.before_photo_url

    @property
    def display_name(self):
        return self.full_name or self.name

    @property
    def age_label(self):
        return f"{self.age} years" if self.age else ""

    @property
    def monthly_amount_display(self):
        if self.amount_needed:
            return f"{self.amount_needed:,.0f}"
        return "50,000"

    @property
    def monthly_amount(self):
        return self.amount_needed or 50000

    @property
    def annual_amount(self):
        return self.monthly_amount * 12

    @property
    def annual_amount_display(self):
        return f"{self.annual_amount:,.0f}"

    @property
    def image(self):
        return self.photo_url

    @property
    def image_alt(self):
        return f"{self.display_name} photo"
