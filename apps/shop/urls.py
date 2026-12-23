from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    path("", views.shop_home, name="list"),
    path("products/", views.product_list, name="products"),
    path("farm-products/", views.shop_page, {"page_key": "shop/farm"}, name="farm"),
    path("livestock/", views.shop_page, {"page_key": "shop/livestock"}, name="livestock"),
    path("merchandise/", views.shop_page, {"page_key": "shop/merchandise"}, name="merchandise"),
    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("product/<int:pk>/checkout/", views.checkout, name="checkout"),
    path("order/<int:pk>/waiting/", views.order_waiting, name="order_waiting"),
    path("order/<int:pk>/success/", views.order_success, name="order_success"),
    path("order/<int:pk>/receipt/", views.order_receipt, name="order_receipt"),
    path("order/<str:order_number>/invoice/", views.order_invoice, name="order_invoice"),
    path("order/notify-paid/", views.order_notify_paid, name="order_notify_paid"),
    path("order-lookup/", views.order_lookup, name="order_lookup"),
    path("track-order/", views.track_order, name="track_order"),
    path("recurring-donations/lookup/", views.recurring_donation_lookup, name="recurring_lookup"),
    path("recurring-donations/action/", views.recurring_donation_action, name="recurring_action"),
    path("sponsorships/lookup/", views.sponsorship_lookup, name="sponsorship_lookup"),
    path("sponsorships/action/", views.sponsorship_action, name="sponsorship_action"),
    path("azampay/callback/", views.azampay_callback, name="azampay_callback"),
]
