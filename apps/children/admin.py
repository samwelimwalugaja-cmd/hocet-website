from django.contrib import admin

from apps.core.admin_site import hocet_admin_site

from .models import Child


@admin.register(Child, site=hocet_admin_site)
class ChildAdmin(admin.ModelAdmin):
    list_display = ("full_name", "age", "dream", "is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("full_name", "name", "story", "story_en")
    prepopulated_fields = {"slug": ("full_name",)}
