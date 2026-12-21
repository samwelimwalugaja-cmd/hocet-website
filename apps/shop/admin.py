from django.contrib import admin

from apps.core.admin_site import hocet_admin_site

from .models import Order, Product


@admin.register(Product, site=hocet_admin_site)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "stock", "is_active", "order")
    list_filter = ("category", "is_active")
    list_editable = ("is_active", "order")
    search_fields = ("title", "summary", "description")
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "summary", "description", "impact")}),
        ("Pricing & Stock", {"fields": ("unit_type", "allowed_units", "unit_prices", "stock")}),
        ("Display", {"fields": ("image", "is_active", "order")}),
    )


@admin.register(Order, site=hocet_admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "product",
        "quantity",
        "unit_type",
        "total_price",
        "payment_method",
        "created_at",
        "is_fulfilled",
    )
    list_filter = ("payment_method", "unit_type", "is_fulfilled", "created_at")
    list_editable = ("is_fulfilled",)
    search_fields = ("full_name", "phone", "address", "product__title")
    autocomplete_fields = ("product",)
