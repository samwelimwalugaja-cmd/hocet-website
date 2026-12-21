from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.all_projects, name="all_projects"),
    path(
        "donations/thank-you/<uuid:reference>/",
        views.donation_thanks,
        name="donation_thanks",
    ),
    path(
        "donations/subscription/<uuid:reference>/cancel/",
        views.cancel_subscription,
        name="cancel_subscription",
    ),
    path("<slug:slug>/donate/", views.donate, name="donate"),
]
