from django.contrib import admin

from apps.core.admin_site import hocet_admin_site

from .models import StaffMember


@admin.register(StaffMember, site=hocet_admin_site)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ("full_name", "role", "group", "subject", "since_year", "is_active", "order")
    list_filter = ("group", "is_active")
    list_editable = ("is_active", "order")
    search_fields = ("full_name", "role", "bio", "subject")
