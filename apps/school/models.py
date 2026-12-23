from django.db import models
from django.templatetags.static import static

from apps.core.models import SoftDeleteModel
from apps.shop.models import Product


class SchoolMilestone(SoftDeleteModel):
    """A timeline milestone shown on the School History page."""

    year = models.CharField(max_length=10)
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to="school/milestones/", blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "year", "pk"]
        verbose_name = "school milestone"
        verbose_name_plural = "school milestones"

    def __str__(self):
        return f"{self.year} - {self.title}"

    @property
    def display_title(self):
        return self.title

    @property
    def image_url(self):
        name = str(self.image) if self.image else ""
        if not name:
            return ""
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            url = static(name)
            return url if url.startswith("/") else f"/{url}"
        return self.image.url


class SchoolProject(SoftDeleteModel):
    class Form(models.TextChoices):
        ALL = "all", "Form 1–4"
        FORM1 = "form1", "Form 1"
        FORM2 = "form2", "Form 2"
        FORM3 = "form3", "Form 3"
        FORM4 = "form4", "Form 4"

    name = models.CharField(max_length=160)
    name_en = models.CharField(max_length=160, blank=True)
    description = models.TextField()
    description_en = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="school/projects/", blank=True, default="img/shop/farm.jpg"
    )
    is_active = models.BooleanField(default=True)
    assigned_forms = models.CharField(
        max_length=10, choices=Form.choices, default=Form.ALL
    )
    product = models.ForeignKey(
        Product,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="school_projects",
        help_text="Linked product sold in the HOCET shop.",
    )
    order = models.PositiveSmallIntegerField(default=0)

    purpose = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    economy = models.TextField(blank=True)
    student_impact = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "school project"
        verbose_name_plural = "school projects"

    def __str__(self):
        return self.name

    @property
    def display_name(self):
        return self.name_en or self.name

    @property
    def display_description(self):
        return self.description_en or self.description

    @property
    def image_url(self):
        name = str(self.image)
        if not name:
            return ""
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            url = static(name)
            return url if url.startswith("/") else f"/{url}"
        return self.image.url

    @property
    def status_label(self):
        return "Active" if self.is_active else "Suspended"

    @property
    def display_purpose(self):
        return self.purpose or f"Students at HOCET run the {self.display_name} as a practical learning project."

    @property
    def display_benefits(self):
        return self.benefits or (
            "The project gives learners hands-on experience in planning, "
            "management and responsible work, while supporting the school "
            "community with useful resources."
        )

    @property
    def display_economy(self):
        return self.economy or (
            "Produce from the project is used in the school and sold to "
            "support further learning activities and project costs."
        )

    @property
    def display_student_impact(self):
        return self.student_impact or (
            "Students build entrepreneurship skills, confidence, teamwork "
            "and a sense of independence through everyday project work."
        )
