from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about_page, name="about"),
    path("about/mission-vision/", views.purpose_page, name="about_mission_vision"),
    path("about/historia/", views.content_page, {"page_key": "about/historia"}, name="about_history"),
    path(
        "about/dhamira-na-maono/",
        views.content_page,
        {"page_key": "about/dhamira-na-maono"},
        name="about_mission",
    ),
    path("about/takwimu/", views.content_page, {"page_key": "about/takwimu"}, name="about_stats"),
    path("programs/", views.content_page, {"page_key": "programs"}, name="programs"),
    path(
        "programs/elimu-bure/",
        views.content_page,
        {"page_key": "programs/elimu-bure"},
        name="program_education",
    ),
    path(
        "programs/malezi-na-hifadhi/",
        views.content_page,
        {"page_key": "programs/malezi-na-hifadhi"},
        name="program_care",
    ),
    path(
        "programs/afya-na-lishe/",
        views.content_page,
        {"page_key": "programs/afya-na-lishe"},
        name="program_health",
    ),
    path(
        "programs/ujuzi-na-uwezeshaji/",
        views.content_page,
        {"page_key": "programs/ujuzi-na-uwezeshaji"},
        name="program_skills",
    ),
    path(
        "programs/child-welfare/",
        views.child_welfare_page,
        name="program_child_welfare",
    ),
    path(
        "programs/education/",
        views.education_support_page,
        name="program_education_support",
    ),
    path(
        "programs/health/",
        views.health_nutrition_page,
        name="program_health_nutrition",
    ),
    path(
        "programs/community/",
        views.community_outreach_page,
        name="program_community",
    ),
    path("gallery/", views.content_page, {"page_key": "gallery"}, name="gallery"),
    path(
        "gallery/picha-za-shule/",
        views.content_page,
        {"page_key": "gallery/picha-za-shule"},
        name="gallery_school",
    ),
    path(
        "gallery/maisha-ya-wanafunzi/",
        views.content_page,
        {"page_key": "gallery/maisha-ya-wanafunzi"},
        name="gallery_student_life",
    ),
    path("gallery/matukio/", views.gallery_events, name="gallery_events"),
    path(
        "gallery/matukio/<int:year>/",
        views.gallery_event_legacy,
        name="gallery_event_legacy",
    ),
    path(
        "gallery/matukio/<slug:kind_slug>/",
        views.gallery_event_type,
        name="gallery_event_type",
    ),
    path(
        "gallery/matukio/<slug:kind_slug>/<int:year>/",
        views.gallery_event_detail,
        name="gallery_event_detail",
    ),
    path(
        "gallery/matukio/<slug:kind_slug>/<int:year>/download.zip",
        views.gallery_event_zip,
        name="gallery_event_zip",
    ),
    path("get-involved/", views.content_page, {"page_key": "involved"}, name="involved"),
    path("get-involved/donate/", views.donate, name="donate"),
    path("get-involved/donate/form/", views.donation_form, name="donation_form"),
    path(
        "get-involved/our-school/",
        views.content_page,
        {"page_key": "get-involved/our-school"},
        name="our_school",
    ),
    path(
        "get-involved/sponsor-a-child/",
        views.sponsor_child,
        name="sponsor_child",
    ),
    path(
        "get-involved/sponsor-a-child/<slug:child_slug>/",
        views.sponsor_child_detail,
        name="sponsor_child_detail",
    ),
    path(
        "get-involved/volunteer/",
        views.content_page,
        {"page_key": "get-involved/volunteer"},
        name="volunteer",
    ),
    path("contact/", views.contact, name="contact"),
    path("healthz/", views.health_check, name="health_check"),
    path("p/<slug:slug>/", views.custom_page, name="custom_page"),

    path(
        "about/who-we-are/",
        views.institutional_page,
        {"page_key": "about/who-we-are"},
        name="about_who",
    ),
    path("about/leadership/", views.leadership_page, name="about_leadership"),
    path("about/board-of-trustees/", views.board_page, name="about_board"),
    path("about/legal/", views.legal_page, name="about_legal"),
    path(
        "about/legal-registration/",
        RedirectView.as_view(pattern_name="core:about_legal", permanent=False),
        name="about_legal_legacy",
    ),
    path("programs/<slug:slug>/", views.program_detail, name="program_detail"),
    path("our-work/", views.work, name="work"),
    path("our-impact/", views.impact_page, name="impact"),
    path(
        "impact/",
        RedirectView.as_view(pattern_name="core:impact", permanent=False),
        name="impact_legacy",
    ),
    path("transparency/", views.transparency, name="transparency"),
    path("about/child-protection/", views.child_protection_page, name="safeguarding"),
    path(
        "child-protection/",
        RedirectView.as_view(pattern_name="core:safeguarding", permanent=False),
        name="safeguarding_legacy",
    ),
    path(
        "get-involved/our-school/academic-programs/",
        views.institutional_page,
        {"page_key": "our-school/academic-programs"},
        name="school_academics",
    ),
    path(
        "get-involved/our-school/teaching-learning/",
        views.institutional_page,
        {"page_key": "our-school/teaching-learning"},
        name="school_teaching",
    ),
    path(
        "get-involved/our-school/student-life/",
        views.institutional_page,
        {"page_key": "our-school/student-life"},
        name="school_student_life",
    ),
    path(
        "get-involved/our-school/admissions/",
        views.institutional_page,
        {"page_key": "our-school/admissions"},
        name="school_admissions",
    ),
    path(
        "get-involved/our-school/academic-calendar/",
        views.institutional_page,
        {"page_key": "our-school/calendar"},
        name="school_calendar",
    ),
    path("get-involved/partner/", views.partner_page, name="partner"),
    path(
        "get-involved/become-a-partner/",
        RedirectView.as_view(pattern_name="core:partner", permanent=False),
        name="partner_legacy",
    ),
    path(
        "get-involved/fundraising/",
        views.institutional_page,
        {"page_key": "get-involved/fundraising"},
        name="fundraising",
    ),
    path(
        "news-events/announcements/",
        views.institutional_page,
        {"page_key": "news/announcements"},
        name="announcements",
    ),
    path("news/success-stories/", views.success_stories_page, name="success_stories"),
    path(
        "news/success-stories/<int:pk>/",
        views.success_story_detail,
        name="success_story_detail",
    ),
    path(
        "news-events/success-stories/",
        RedirectView.as_view(pattern_name="core:success_stories", permanent=False),
        name="success_stories_legacy",
    ),
    path(
        "news-events/photo-gallery/",
        views.institutional_page,
        {"page_key": "news/photo-gallery"},
        name="photo_gallery",
    ),
    path("news/videos/", views.video_gallery_page, name="video_gallery"),
    path(
        "news-events/video-gallery/",
        RedirectView.as_view(pattern_name="core:video_gallery", permanent=False),
        name="video_gallery_legacy",
    ),
]
