from django.contrib import admin

from apps.core.admin_site import hocet_admin_site

from .models import Order, PaymentTransaction, Product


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
        "order_number",
        "full_name",
        "product",
        "quantity",
        "unit_type",
        "total_price",
        "payment_method",
        "payment_status",
        "fulfillment_status",
        "created_at",
        "is_fulfilled",
    )
    list_filter = (
        "payment_status",
        "fulfillment_status",
        "payment_method",
        "unit_type",
        "is_fulfilled",
        "created_at",
    )
    list_editable = ("is_fulfilled",)
    search_fields = ("order_number", "azampay_transaction_id", "full_name", "phone", "address", "product__title")
    autocomplete_fields = ("product",)
    readonly_fields = ("order_number", "azampay_transaction_id", "paid_at")


@admin.register(PaymentTransaction, site=hocet_admin_site)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ("external_id", "order", "provider", "status", "amount", "reference", "created_at")
    list_filter = ("status", "provider", "created_at")
    search_fields = ("external_id", "reference", "order__order_number", "order__full_name")
    autocomplete_fields = ("order",)
