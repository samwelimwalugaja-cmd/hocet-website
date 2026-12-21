from django.db import models
from django.utils import timezone


class PageVisit(models.Model):
    """A single page view recorded by :class:`VisitTrackingMiddleware`."""

    path = models.CharField(max_length=500, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True)
    user_agent = models.TextField(blank=True, default="")
    visited_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ("-visited_at",)
        indexes = [
            models.Index(fields=["ip_address", "visited_at"]),
        ]
        verbose_name = "Page visit"
        verbose_name_plural = "Page visits"

    def __str__(self):
        return f"{self.path} - {self.ip_address or 'unknown'} - {self.visited_at:%Y-%m-%d %H:%M}"
