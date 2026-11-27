from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from apps.core import views as core_views
from apps.core.admin_site import hocet_admin_site

urlpatterns = [
    path("admin/", hocet_admin_site.urls),
    path("chatwidget/", include("chatwidget.urls")),
    path("get-involved/our-school/", include("apps.school.urls")),
    path("projects/", include("apps.projects.urls")),
    path("children/", include("apps.children.urls")),
    path("news/success-stories/", core_views.success_stories_page, name="success_stories_public"),
    path("news/success-stories/<int:pk>/", core_views.success_story_detail, name="success_story_detail_public"),
    path("news/videos/", core_views.video_gallery_page, name="videos_public"),
    path("news/", include("apps.news.urls")),
    path("shop/", include("apps.shop.urls")),
    path("get-involved/our-team/", include("apps.team.urls")),
    path("dashboard/page-builder/", include("apps.pagebuilder.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("", include("apps.core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
