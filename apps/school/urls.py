from django.urls import path

from . import views

app_name = "school"

urlpatterns = [
    path("staff/", views.school_staff, name="staff"),
    path("projects/", views.school_projects, name="projects"),
    path("projects/<int:pk>/", views.project_detail, name="project_detail"),
]
