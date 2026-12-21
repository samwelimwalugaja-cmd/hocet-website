from datetime import timedelta

from django.conf import settings
from django.db import models
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone

from apps.core.models import SoftDeleteModel


class Post(SoftDeleteModel):
    title = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(max_length=220, unique=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={"is_staff": True},
        related_name="news_posts",
    )
    content = models.TextField()
    content_en = models.TextField(blank=True)
    image = models.ImageField(upload_to="news/", blank=True)

    class Category(models.TextChoices):
        NEWS = "news", "News"
        ANNOUNCEMENT = "announcement", "Announcement"
        EVENT = "event", "Event"
        SUCCESS_STORY = "success", "Success Story"

    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.NEWS, db_index=True
    )
    publish_date = models.DateTimeField(default=timezone.now, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    is_published = models.BooleanField(default=True)
    is_highlighted = models.BooleanField(
        default=False,
        help_text="Show a NEW badge while this post is recent.",
    )
    highlight_duration_days = models.PositiveSmallIntegerField(
        default=7,
        help_text="How many days the NEW badge stays visible.",
    )

    class Meta:
        ordering = ["-publish_date", "-created_at"]
        verbose_name = "news post"
        verbose_name_plural = "news posts"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("news:detail", kwargs={"slug": self.slug})

    @property
    def display_title(self):
        return self.title_en or self.title

    @property
    def display_content(self):
        return self.content_en or self.content

    @property
    def author_name(self):
        if not self.author:
            return ""
        return self.author.get_full_name() or self.author.username

    @property
    def display_category(self):
        return self.get_category_display()

    @property
    def is_new(self):
        if not self.is_highlighted:
            return False
        anchor = self.publish_date or self.created_at
        return anchor >= timezone.now() - timedelta(
            days=self.highlight_duration_days
        )

    @classmethod
    def has_active_highlights(cls):
        recent = cls.objects.filter(
            is_published=True, is_highlighted=True
        ).order_by("-publish_date")[:50]
        return any(post.is_new for post in recent)

    @property
    def excerpt(self):
        text = " ".join((self.display_content or "").split())
        if len(text) > 160:
            return f"{text[:157].rstrip()}..."
        return text

    @property
    def image_url(self):
        if not self.image:
            return ""
        name = str(self.image)
        if name.startswith(("http://", "https://", "/")):
            return name
        if name.startswith("img/"):
            url = static(name)
        else:
            url = self.image.url
        return url if url.startswith("/") else f"/{url}"
