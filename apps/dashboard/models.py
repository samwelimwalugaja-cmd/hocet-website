from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel


class ManualPayment(SoftDeleteModel):
    class PaymentMethod(models.TextChoices):
        M_PESA = "m_pesa", "M-Pesa"
        AIRTEL = "airtel", "Airtel Money"
        TIGO = "tigo", "Tigo Pesa"
        BANK = "bank", "Bank Transfer"
        CASH = "cash", "Cash"
        OTHER = "other", "Other"

    name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40)
    amount = models.PositiveIntegerField()
    payment_method = models.CharField(
        max_length=40,
        choices=PaymentMethod.choices,
        default=PaymentMethod.M_PESA,
    )
    description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    confirmed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="confirmed_manual_payments",
    )
    order = models.OneToOneField(
        "shop.Order",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="manual_payment",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "manual payment"
        verbose_name_plural = "manual payments"

    def __str__(self):
        return f"{self.name} - {self.amount:,} TZS ({self.get_payment_method_display()})"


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
