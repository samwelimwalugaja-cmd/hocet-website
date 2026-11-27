from django.urls import path

from . import views

app_name = "pagebuilder"

urlpatterns = [
    path(
        "edit/<str:target_type>/<path:target_key>/",
        views.PageBuilderView.as_view(),
        name="edit",
    ),
    path(
        "api/<str:target_type>/<path:target_key>/save/",
        views.BuilderSaveView.as_view(),
        name="save",
    ),
    path(
        "api/<str:target_type>/<path:target_key>/publish/",
        views.BuilderPublishView.as_view(),
        name="publish",
    ),
    path("api/upload/", views.BuilderUploadView.as_view(), name="upload"),
]
