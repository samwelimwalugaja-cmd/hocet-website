from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    path("", views.shop_page, {"page_key": "shop"}, name="list"),
    path("farm-products/", views.shop_page, {"page_key": "shop/farm"}, name="farm"),
    path("livestock/", views.shop_page, {"page_key": "shop/livestock"}, name="livestock"),
    path("merchandise/", views.shop_page, {"page_key": "shop/merchandise"}, name="merchandise"),
    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("product/<int:pk>/checkout/", views.checkout, name="checkout"),
    path("order/<int:pk>/success/", views.order_success, name="order_success"),
]
