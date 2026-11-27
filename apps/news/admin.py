from django.contrib import admin

from apps.core.admin_site import hocet_admin_site

from .models import Post


@admin.register(Post, site=hocet_admin_site)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "created_at", "is_published")
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "content")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "created_at"
