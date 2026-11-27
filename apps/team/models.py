from django.db import models
from django.templatetags.static import static

from apps.core.models import SoftDeleteModel


class StaffMember(SoftDeleteModel):
    class Group(models.TextChoices):
        HEADQUARTERS = "headquarters", "Headquarters"
        TEACHER = "teacher", "Teacher"
        SCHOOL_LEADERSHIP = "school_leadership", "School Leadership"

    full_name = models.CharField(max_length=160)
    role = models.CharField(max_length=120)
    role_en = models.CharField(max_length=120, blank=True)
    group = models.CharField(
        max_length=20,
        choices=Group.choices,
        default=Group.HEADQUARTERS,
    )
    photo = models.ImageField(upload_to="team/", blank=True)
    bio = models.TextField()
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(max_length=160, blank=True)
    facebook = models.URLField(max_length=220, blank=True)
    linkedin = models.URLField(max_length=220, blank=True)
    twitter = models.URLField(max_length=220, blank=True)
    instagram = models.URLField(max_length=220, blank=True)
    subject = models.CharField(max_length=120, blank=True)
    since_year = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "full_name"]
        verbose_name = "team member"
        verbose_name_plural = "team members"

    def __str__(self):
        return self.full_name

    @property
    def display_role(self):
        return self.role_en or self.role

    @property
    def portal_role(self):
        if self.role_en:
            return self.role_en
        if " / " in self.role:
            return self.role.split(" / ", 1)[1]
        return self.role

    @property
    def photo_url(self):
        if not self.photo:
            return ""
        name = str(self.photo)
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            url = static(name)
        else:
            url = self.photo.url
        return url if url.startswith("/") else f"/{url}"
