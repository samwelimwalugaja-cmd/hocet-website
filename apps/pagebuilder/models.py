from django.db import models


class PageBuilderDesign(models.Model):
    """Draft and published layout for a page edited in HOCET Page Builder."""

    TARGET_STANDARD = "standard"
    TARGET_HOME = "home"
    TARGET_CUSTOM = "custom"
    TARGET_CHOICES = (
        (TARGET_STANDARD, "Standard page"),
        (TARGET_HOME, "Homepage"),
        (TARGET_CUSTOM, "Custom page"),
    )

    target_type = models.CharField(max_length=20, choices=TARGET_CHOICES)
    target_key = models.CharField(max_length=200)
    draft = models.JSONField(default=dict, blank=True)
    published = models.JSONField(default=dict, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("target_type", "target_key")
        ordering = ["target_type", "target_key"]

    def __str__(self):
        return "%s: %s" % (self.get_target_type_display(), self.target_key)
