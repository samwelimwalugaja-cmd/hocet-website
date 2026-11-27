from django.contrib import admin

from apps.core.admin_site import hocet_admin_site

from .models import DonationPledge, Project


@admin.register(Project, site=hocet_admin_site)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "status",
        "target_amount",
        "raised_amount",
        "is_featured",
        "order",
    )
    list_filter = ("status", "is_featured")
    list_editable = ("is_featured", "order")
    search_fields = ("title", "title_en", "summary", "summary_en")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(DonationPledge, site=hocet_admin_site)
class DonationPledgeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "project",
        "amount",
        "payment_method",
        "is_recurring",
        "subscription_status",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "payment_method",
        "is_recurring",
        "subscription_status",
        "project",
    )
    search_fields = (
        "name",
        "email",
        "phone",
        "child_slug",
        "payment_reference",
        "reference",
        "project__title",
    )
    readonly_fields = ("reference", "created_at", "updated_at")
