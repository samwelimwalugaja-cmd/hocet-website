import json
import re
import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.core.icons import ICON_CHOICES
from apps.core.contact_email import send_contact_email
from apps.core.home_content import clear_cache
from apps.core.models import (
    ContactFormField,
    ContactMessage,
    ContactRecipient,
    CustomPage,
    CustomPageCta,
    CustomPageSection,
    EventAlbum,
    HomeSectionOrder,
    HomeValue,
    EventType,
    HeroSlide,
    NavItem,
    PageContentOverride,
    PageExtraSection,
    PageVisibility,
    SiteSettings,
    SiteText,
    Video,
)
from apps.core.page_editing import collect_fields
from apps.news.models import Post
from apps.shop.models import Order, Product
from apps.team.models import StaffMember

from .forms import DEFAULT_CTA, CustomPageSectionForm, StaffProfileForm, TeamForm
from .views import _site_page_entries

User = get_user_model()


class DashboardAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="staff.user",
            password="StrongPass123!",
            is_staff=True,
        )
        cls.admin = User.objects.create_superuser(
            username="admin.user",
            email="admin@hocet.ac.tz",
            password="StrongPass123!",
        )

    def test_staff_pages_render(self):
        self.client.force_login(self.staff)
        names = [
            "home",
            "profile",
            "settings",
            "trash",
            "news_list",
            "news_create",
            "project_list",
            "project_create",
            "product_list",
            "product_create",
            "team_list",
            "team_create",
            "child_list",
            "child_create",
            "order_list",
            "contact_list",
        ]
        for name in names:
            with self.subTest(name=name):
                response = self.client.get(reverse(f"dashboard:{name}"))
                self.assertEqual(response.status_code, 200)

    def test_staff_cannot_access_django_admin(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("hocet_admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_hocet_admin_can_access_django_admin(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("hocet_admin:index"))
        self.assertEqual(response.status_code, 200)

    def test_settings_page_for_staff(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:settings"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Account")

    def test_sidebar_follows_website_navigation(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)
        for label in (
            "Home",
            "About Us",
            "Programs & Projects",
            "News & Events",
            "Get Involved",
            "Contact",
            "Site Tools",
        ):
            with self.subTest(label=label):
                self.assertContains(response, label)
        for url in (
            reverse("dashboard:homepage"),
            reverse("dashboard:hero_list"),
            reverse("dashboard:manage_section", kwargs={"section": "about"}),
            reverse("dashboard:page_list"),
            reverse("dashboard:site_text_list"),
            reverse("dashboard:page_section_list"),
            reverse("dashboard:page_visibility"),
            reverse("dashboard:navigation"),
            reverse("dashboard:contact_list"),
            reverse("dashboard:product_list"),
        ):
            with self.subTest(url=url):
                self.assertContains(response, url)
        self.assertGreater(response.content.decode().count('class="nav-submenu"'), 10)

    def test_sidebar_active_state_and_colours(self):
        self.client.force_login(self.staff)
        html = self.client.get(reverse("dashboard:home")).content.decode()
        for icon in ("ph-tree-structure", "ph-newspaper", "ph-hand-heart"):
            with self.subTest(icon=icon):
                self.assertIsNone(
                    re.search(
                        r'nav-link active"[^>]*>\s*<span class="nav-icon"><i class="ph '
                        + re.escape(icon)
                        + r'"',
                        html,
                    )
                )
        self.assertEqual(html.count('class="nav-link active"'), 1)

        def top_level_active(page_html):
            return re.findall(
                r'nav-link active"[^>]*>\s*<span class="nav-icon"><i class="ph [^"]+"></i></span>\s*<span class="nav-text">([^<]+)',
                page_html,
            )

        for url, label in (
            (reverse("dashboard:program_list"), "Programs & Projects"),
            (reverse("dashboard:news_list"), "News & Events"),
            (
                reverse("dashboard:manage_section", kwargs={"section": "school"}),
                "Get Involved",
            ),
            (reverse("dashboard:homepage"), "Home"),
            (reverse("dashboard:contact_list"), "Contact"),
        ):
            with self.subTest(label=label):
                self.assertIn(
                    label,
                    top_level_active(self.client.get(url).content.decode()),
                )

        css = (
            settings.BASE_DIR / "static/vendor/trendyadmin/css/hocet.css"
        ).read_text(encoding="utf-8")
        self.assertIn("background: #0580c7;", css)
        self.assertIn("background-color: #ffffff;", css)
        self.assertIn("background-image: none;", css)

    def test_login_page_is_clean(self):
        response = self.client.get(reverse("dashboard:login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Staff Portal")
        self.assertNotContains(response, "<footer")
        self.assertNotContains(response, 'class="header"')

    def test_staff_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse("dashboard:login"),
            {"username": "staff.user", "password": "StrongPass123!"},
        )
        self.assertRedirects(response, reverse("dashboard:home"))


class SoftDeleteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="staff.soft",
            password="StrongPass123!",
            is_staff=True,
        )
        cls.post = Post.objects.create(
            title="Habari ya majaribio",
            slug="habari-ya-majaribio",
            content="Maudhui.",
        )

    def test_delete_is_soft_and_can_be_restored(self):
        self.client.force_login(self.staff)
        article_url = self.post.get_absolute_url()
        self.assertContains(self.client.get(article_url), "Habari ya majaribio")

        response = self.client.post(
            reverse("dashboard:news_delete", kwargs={"slug": self.post.slug})
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())
        self.assertTrue(
            Post.all_objects.filter(pk=self.post.pk, is_deleted=True).exists()
        )
        self.assertEqual(self.client.get(article_url).status_code, 404)

        response = self.client.post(
            reverse(
                "dashboard:restore",
                kwargs={"model_key": "news", "pk": self.post.pk},
            )
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())
        self.assertContains(self.client.get(article_url), "Habari ya majaribio")

class LiveFormAndMediaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="staff.forms",
            password="StrongPass123!",
            is_staff=True,
        )

    def test_dashboard_form_has_live_validation_and_preview(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:news_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-live-form")
        self.assertContains(response, "data-live-validate")
        self.assertContains(response, "data-image-preview")
        self.assertContains(response, "data-preview-for")
        self.assertContains(response, "form-validation.js")

    def test_hero_pages_render(self):
        self.client.force_login(self.staff)
        for name in ("hero_list", "hero_create"):
            with self.subTest(name=name):
                self.assertEqual(
                    self.client.get(reverse(f"dashboard:{name}")).status_code, 200
                )

    def test_home_hero_images_come_from_database(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/static/img/hero/hero-1.jpg")

    def test_product_image_url_supports_static_and_uploads(self):
        legacy = Product(title="Legacy", slug="legacy", category="farm", image="img/shop/all.jpg")
        self.assertTrue(legacy.image_url.startswith("/static/"))
        uploaded = Product(title="Uploaded", slug="uploaded", category="farm", image="shop/new.jpg")
        self.assertIn("/media/shop/new.jpg", uploaded.image_url)

class StaffPagesRewriteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hq = StaffMember.objects.create(
            full_name="Asha Mwangi",
            role="Founder & Director",
            group=StaffMember.Group.HEADQUARTERS,
            bio="Bio that should not be shown on the card.",
            facebook="https://facebook.com/asha",
            instagram="https://instagram.com/asha",
        )
        cls.teacher = StaffMember.objects.create(
            full_name="Teacher John",
            role="Teacher",
            group=StaffMember.Group.TEACHER,
        )
        cls.leader = StaffMember.objects.create(
            full_name="David Kimaro",
            role="Headmaster",
            group=StaffMember.Group.SCHOOL_LEADERSHIP,
            subject="Mathematics",
            since_year="2015",
        )

    def test_our_team_shows_only_headquarters_and_clean_cards(self):
        response = self.client.get(reverse("team:list"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Asha Mwangi", content)
        self.assertIn("Founder &amp; Director", content)
        self.assertNotIn("Teacher John", content)
        self.assertNotIn("Bio that should not be shown", content)
        self.assertNotIn("asha@hocet.ac.tz", content)
        self.assertIn("instagram.com/asha", content)

    def test_our_school_shows_school_leaders_and_teachers(self):
        response = self.client.get(reverse("core:our_school"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("David Kimaro", content)
        self.assertIn("Mathematics", content)
        self.assertIn("Since 2015", content)
        self.assertIn("Teacher John", content)
        self.assertIn("Our Teachers", content)

    def test_login_page_is_english_only(self):
        response = self.client.get(reverse("dashboard:login"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        for word in ("Username", "Password", "Sign In", "Welcome back"):
            self.assertIn(word, content)
        for word in ("Jina la Mtumiaji", "Nenosiri", "Ingia", "Karibu", "Rudi kwenye"):
            self.assertNotIn(word, content)
        self.assertIn("bg-grid-white", content)
        self.assertIn("from-hocet/85", content)

    def test_login_uses_local_styles_and_password_toggle(self):
        response = self.client.get(reverse("dashboard:login"))
        content = response.content.decode()
        self.assertIn('id="hocet-password-toggle"', content)
        self.assertIn("login_password_toggle.js", content)
        self.assertIn("css/tailwind.css", content)
        self.assertNotIn("cdn.tailwindcss.com", content)


class NewDashboardFeaturesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="features.staff",
            password="StrongPass123!",
            email="registered@hocet.ac.tz",
            is_staff=True,
        )
        cls.product = Product.objects.create(
            title="Mazao",
            slug="mazao",
            category="farm",
            summary="Mazao ya shamba",
            description="Maelezo",
            impact="Athari",
        )

    def test_team_form_has_group_and_social_fields(self):
        fields = TeamForm().fields
        self.assertIn("group", fields)
        self.assertIn("has_facebook", fields)
        self.assertIn("has_instagram", fields)
        self.assertIn("has_linkedin", fields)
        self.assertNotIn("has_twitter", fields)

    def test_order_confirmation_sends_sms_and_records_it(self):
        order = Order.objects.create(
            product=self.product,
            full_name="Mteja",
            phone="+255700000000",
            address="Dar es Salaam",
            preferred_date="2026-12-01",
        )
        self.client.force_login(self.staff)
        with patch("apps.dashboard.views.send_sms", return_value=True) as send:
            response = self.client.post(
                reverse("dashboard:order_confirm", kwargs={"pk": order.pk})
            )
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertTrue(order.is_fulfilled)
        self.assertIsNotNone(order.notified_at)
        send.assert_called_once()
        message = send.call_args.args[1]
        self.assertIn("confirmed", message.lower())
        self.assertIn("Asante kwa kusaidia HOCET", message)

    def test_profile_update_cannot_change_email(self):
        self.assertNotIn("email", StaffProfileForm().fields)
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:profile") + "?tab=edit")
        self.assertNotContains(response, 'name="email"')
        self.assertContains(response, "registered@hocet.ac.tz")

        response = self.client.post(
            reverse("dashboard:profile"),
            {
                "action": "profile",
                "first_name": "Asha",
                "last_name": "Mwangi",
                "email": "changed@hocet.ac.tz",
                "phone": "+255700111111",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.first_name, "Asha")
        self.assertEqual(self.staff.phone, "+255700111111")
        self.assertEqual(self.staff.email, "registered@hocet.ac.tz")


class FinalAuditTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="audit.staff",
            password="StrongPass123!",
            is_staff=True,
        )

    def test_all_manage_sections_render_for_staff(self):
        self.client.force_login(self.staff)
        sections = [
            "about",
            "school",
            "programs",
            "get-involved",
            "news",
            "impact",
            "transparency",
            "child-protection",
            "contact",
            "footer",
        ]
        for section in sections:
            with self.subTest(section=section):
                response = self.client.get(
                    reverse("dashboard:manage_section", kwargs={"section": section})
                )
                self.assertEqual(response.status_code, 200)

    def test_manage_sections_require_staff(self):
        response = self.client.get(
            reverse("dashboard:manage_section", kwargs={"section": "about"})
        )
        self.assertEqual(response.status_code, 302)

    def test_video_can_be_added_and_soft_deleted(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse("dashboard:video_create"),
            {
                "title": "HOCET Open Day",
                "title_en": "HOCET Open Day",
                "description_en": "A look inside our school.",
                "video_url": "https://www.youtube.com/watch?v=abc123",
                "order": 1,
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        video = Video.objects.get(title="HOCET Open Day")
        self.assertEqual(
            video.embed_url, "https://www.youtube.com/embed/abc123"
        )
        public_url = reverse("core:video_gallery")
        self.assertContains(self.client.get(public_url), "HOCET Open Day")

        response = self.client.get(reverse("dashboard:video_delete", kwargs={"pk": video.pk}))
        self.assertEqual(response.status_code, 200)
        response = self.client.post(reverse("dashboard:video_delete", kwargs={"pk": video.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Video.objects.filter(pk=video.pk).exists())
        self.assertNotContains(self.client.get(public_url), "HOCET Open Day")

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_video_form_has_video_upload_and_automatic_publish_date(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:video_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose Video")
        self.assertContains(response, "Thumbnail image (optional)")
        form = response.context["form"]
        self.assertFalse(form.fields["video_url"].required)
        self.assertNotIn("publish_date", form.fields)

        upload = SimpleUploadedFile(
            "open-day.mp4", b"video-bytes", content_type="video/mp4"
        )
        response = self.client.post(
            reverse("dashboard:video_create"),
            {
                "title": "Uploaded video",
                "title_en": "Uploaded video",
                "video_url": "",
                "video_file": upload,
                "order": 2,
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        video = Video.objects.get(title="Uploaded video")
        self.assertTrue(video.video_file.name.startswith("videos/files/"))
        self.assertTrue(video.is_uploaded)
        self.assertIn("/media/videos/files/", video.media_url)
        self.assertIsNotNone(video.publish_date)

    def test_legal_registration_numbers_are_editable(self):
        site = SiteSettings.load()
        site.trusteeship_ref = "9999"
        site.tin = "123456789"
        site.school_reg_number = "S9999"
        site.save()
        self.client.force_login(self.staff)
        response = self.client.get(reverse("core:about_legal"))
        self.assertContains(response, "9999")
        self.assertContains(response, "123456789")
        self.assertContains(response, "S9999")


class EditFormVisibilityAndSaveTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(username="event.staff", password="StrongPass123!", is_staff=True)
        cls.outsider = User.objects.create_user(username="event.outsider", password="StrongPass123!")
        cls.event_type, _ = EventType.objects.get_or_create(
            slug="graduation", defaults={"name": "Graduation"}
        )
        cls.album = EventAlbum.objects.create(event_type=cls.event_type, year=2026)

    def test_edit_form_is_visible_without_opening_an_accordion(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:event_edit", kwargs={"pk": self.album.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, "Event Details")
        self.assertNotContains(response, 'data-bs-target="#event-fields"')
        self.assertContains(response, 'name="year"')

    def test_staff_can_post_edit_with_csrf_token(self):
        client = self.client_class(enforce_csrf_checks=True)
        client.force_login(self.staff)
        token = client.get(reverse("dashboard:event_edit", kwargs={"pk": self.album.pk})).cookies["csrftoken"].value
        response = client.post(
            reverse("dashboard:event_edit", kwargs={"pk": self.album.pk}),
            {
                "csrfmiddlewaretoken": token,
                "event_type": self.event_type.pk,
                "year": 2026,
                "title": "Graduation 2026",
                "title_en": "Graduation 2026",
                "summary": "",
                "summary_en": "",
                "order": 0,
            },
            HTTP_REFERER="http://testserver/dashboard/events/album/%s/edit/" % self.album.pk,
        )
        self.assertEqual(response.status_code, 302)
        self.album.refresh_from_db()
        self.assertEqual(self.album.title, "Graduation 2026")

    def test_non_staff_gets_friendly_403_page(self):
        self.client.force_login(self.outsider)
        response = self.client.get(reverse("dashboard:event_edit", kwargs={"pk": self.album.pk}))
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "Access denied", status_code=403)

    def test_homepage_editor_forms_are_visible_by_default(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("dashboard:homepage"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "collapse")
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'id="id_')
        self.assertContains(response, "data-accordion-trigger")
        self.assertEqual(response.content.decode().count('aria-expanded="true"'), 0)
        self.assertNotContains(response, "ce-accordion-panel is-open")
        self.assertContains(response, "Choose Image")
        self.assertContains(response, "Compress Image")
        self.assertContains(response, "Crop Image")


class MessagesAndSiteSettingsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(username="cms.staff", password="StrongPass123!", is_staff=True)
        cls.admin = User.objects.create_superuser(username="cms.admin", email="cms@hocet.ac.tz", password="StrongPass123!")
        cls.message = ContactMessage.objects.create(
            name="Jane Doe", email="jane@example.com", phone="+255700000001",
            subject="Question", message="How can I sponsor a child?",
        )

    def test_message_detail_marks_read_and_delete_moves_to_trash(self):
        self.client.force_login(self.staff)
        detail_url = reverse("dashboard:contact_detail", kwargs={"pk": self.message.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "How can I sponsor a child?")
        self.message.refresh_from_db()
        self.assertTrue(self.message.is_read)

        response = self.client.post(reverse("dashboard:contact_delete", kwargs={"pk": self.message.pk}))
        self.assertEqual(response.status_code, 302)
        self.message.refresh_from_db()
        self.assertTrue(self.message.is_deleted)

        self.client.force_login(self.admin)
        response = self.client.get(reverse("dashboard:trash"))
        self.assertContains(response, self.message.subject)

    def test_site_settings_colours_are_editable(self):
        self.client.force_login(self.admin)
        settings_obj = SiteSettings.load()
        response = self.client.get(reverse("dashboard:settings") + "?tab=website")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Colour Palette")
        self.assertContains(response, "data-color-picker")

        response = self.client.post(
            reverse("dashboard:settings"),
            {
                "action": "site",
                "founder_name": settings_obj.founder_name,
                "founder_role": settings_obj.founder_role,
                "institution_name": settings_obj.institution_name,
                "trusteeship_ref": settings_obj.trusteeship_ref,
                "tin": settings_obj.tin,
                "school_name": settings_obj.school_name,
                "school_reg_number": settings_obj.school_reg_number,
                "necta_centre_number": settings_obj.necta_centre_number,
                "primary_color": "#123456",
                "secondary_color": "#046ea9",
                "header_bg_color": "#0580c7",
                "footer_bg_color": "#02263c",
                "text_color": "#333333",
                "heading_color": "#222222",
                "background_color": "#ffffff",
                "facebook_url": "https://facebook.com/hocet",
                "instagram_url": "https://instagram.com/hocet",
                "youtube_url": "https://youtube.com/hocet",
            },
        )
        self.assertEqual(response.status_code, 302)
        settings_obj.refresh_from_db()
        self.assertEqual(settings_obj.primary_color, "#123456")
        self.assertEqual(settings_obj.youtube_url, "https://youtube.com/hocet")

        home = self.client.get(reverse("core:home")).content.decode()
        self.assertIn("--color-hocet: #123456", home)
        self.assertNotIn("aria-label=\"X\"", home)

    def test_dashboard_footer_is_rendered_and_editable(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("dashboard:home"))
        self.assertContains(response, "footer-content")
        self.assertContains(response, "Samweli Mwalugaja")
        self.assertContains(response, "Designed by")
        self.assertContains(response, "hocet_blue_logo.png")
        self.assertNotContains(response, "footer-brand-mark")
        self.assertNotIn(">About<", response.content.decode())

        settings_obj = SiteSettings.load()
        response = self.client.get(reverse("dashboard:settings") + "?tab=website")
        self.assertContains(response, "Dashboard Footer")

        response = self.client.post(
            reverse("dashboard:settings"),
            {
                "action": "site",
                "founder_name": settings_obj.founder_name,
                "founder_role": settings_obj.founder_role,
                "institution_name": settings_obj.institution_name,
                "trusteeship_ref": settings_obj.trusteeship_ref,
                "tin": settings_obj.tin,
                "school_name": settings_obj.school_name,
                "school_reg_number": settings_obj.school_reg_number,
                "necta_centre_number": settings_obj.necta_centre_number,
                "primary_color": "#0580c7",
                "secondary_color": "#046ea9",
                "header_bg_color": "#0580c7",
                "footer_bg_color": "#0580c7",
                "text_color": "#333333",
                "heading_color": "#333333",
                "background_color": "#ffffff",
                "dashboard_footer_copyright": "© 2026 HOCET. All Rights Reserved. Edited",
                "dashboard_footer_about_url": "/about/",
                "dashboard_footer_designed_by": "Samweli Mwalugaja",
                "dashboard_footer_designed_by_url": "https://example.com/samweli",
            },
        )
        self.assertEqual(response.status_code, 302)
        settings_obj.refresh_from_db()
        self.assertEqual(
            settings_obj.dashboard_footer_copyright,
            "© 2026 HOCET. All Rights Reserved. Edited",
        )
        dashboard = self.client.get(reverse("dashboard:home"))
        self.assertContains(dashboard, "All Rights Reserved. Edited")
        self.assertContains(dashboard, 'href="https://example.com/samweli"')


class StaffEditPublishingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="staff.publish", password="StrongPass123!", is_staff=True
        )

    def setUp(self):
        self.client.force_login(self.staff)

    def tearDown(self):
        clear_cache()

    def test_homepage_stat_edit_reaches_website(self):
        data = {"text_stat1_number": "24"}
        for index in range(1, 8):
            data["value_icon_%d" % index] = HomeValue.ICON_CHOICES[0][0]
        response = self.client.post(reverse("dashboard:homepage"), data)
        self.assertEqual(response.status_code, 302)
        home = self.client.get(reverse("core:home")).content.decode()
        self.assertIn("statCounters(['24'", home)
        self.assertIn(">24<", home)
        self.assertNotIn("statCounters(['20'", home)

    def _homepage_post_data(self, **extra):
        data = {"text_stat1_number": "24"}
        for index in range(1, 8):
            data["value_icon_%d" % index] = HomeValue.ICON_CHOICES[0][0]
        data.update(extra)
        return data

    def test_delete_and_restore_homepage_section(self):
        self.client.get(reverse("dashboard:homepage"))
        gallery = HomeSectionOrder.objects.get(key="gallery")
        response = self.client.post(
            reverse("dashboard:homepage"),
            self._homepage_post_data(
                action="delete_section:%d" % gallery.pk,
                **{
                    "section-row-pk": [
                        str(row.pk)
                        for row in HomeSectionOrder.objects.filter(is_visible=True)
                    ]
                },
            ),
        )
        self.assertEqual(response.status_code, 302)
        gallery.refresh_from_db()
        self.assertFalse(gallery.is_visible)
        home = self.client.get(reverse("core:home")).content.decode()
        self.assertIn('[data-home-section="gallery"]{display:none !important;}', home)

        response = self.client.post(
            reverse("dashboard:homepage"),
            self._homepage_post_data(action="restore_section:%d" % gallery.pk),
        )
        self.assertEqual(response.status_code, 302)
        gallery.refresh_from_db()
        self.assertTrue(gallery.is_visible)
        home = self.client.get(reverse("core:home")).content.decode()
        self.assertNotIn('[data-home-section="gallery"]{display:none', home)

    def test_add_section_above_selected_section(self):
        self.client.get(reverse("dashboard:homepage"))
        gallery = HomeSectionOrder.objects.get(key="gallery")
        gallery.is_visible = False
        gallery.save(update_fields=["is_visible"])
        values = HomeSectionOrder.objects.get(key="values")
        response = self.client.post(
            reverse("dashboard:homepage"),
            self._homepage_post_data(
                action="add_section",
                **{
                    "add-section-key": "gallery",
                    "add-section-position": "above",
                    "add-section-target": str(values.pk),
                    "section-row-pk": [
                        str(row.pk)
                        for row in HomeSectionOrder.objects.filter(is_visible=True)
                    ],
                },
            ),
        )
        self.assertEqual(response.status_code, 302)
        gallery.refresh_from_db()
        values.refresh_from_db()
        self.assertTrue(gallery.is_visible)
        self.assertLess(gallery.order, values.order)

    def test_stat_counter_js_uses_saved_values(self):
        script = Path(settings.BASE_DIR / "static/js/main.js").read_text(encoding="utf-8")
        self.assertIn('Alpine.data("statCounters", (savedTargets', script)
        self.assertIn("targets: targets", script)
        self.assertNotIn("targets: [20, 500, 4, 100]", script)

    def test_custom_page_text_edit_reaches_website(self):
        page = CustomPage.objects.create(
            title="Before", slug="publish-check", status=CustomPage.Status.PUBLISHED
        )
        CustomPageSection.objects.create(
            page=page, title="Old heading", body="Old paragraph"
        )
        section = page.sections.get()
        data = {
            "title": "After",
            "slug": "publish-check",
            "body": "",
            "status": CustomPage.Status.PUBLISHED,
            "hero_style": page.hero_style,
            "hero_background_color": page.hero_background_color,
            "nav_menu": page.nav_menu,
            "order": str(page.order),
            "sections-TOTAL_FORMS": "1",
            "sections-INITIAL_FORMS": "1",
            "sections-MIN_NUM_FORMS": "0",
            "sections-MAX_NUM_FORMS": "40",
            "sections-0-id": str(section.pk),
            "cta-TOTAL_FORMS": "0",
            "cta-INITIAL_FORMS": "0",
            "cta-MIN_NUM_FORMS": "0",
            "cta-MAX_NUM_FORMS": "10",
        }
        for name in CustomPageSectionForm().fields:
            if name in ("id", "DELETE"):
                continue
            value = getattr(section, name, "")
            if isinstance(value, bool):
                data["sections-0-" + name] = "on" if value else ""
            else:
                data["sections-0-" + name] = "" if value is None else str(value)
        data["sections-0-title"] = "New heading"
        data["sections-0-body"] = "New paragraph"
        response = self.client.post(
            reverse("dashboard:custom_page_edit", kwargs={"pk": page.pk}), data
        )
        self.assertEqual(response.status_code, 302)
        html = self.client.get(page.get_absolute_url()).content.decode()
        self.assertIn("New heading", html)
        self.assertIn("New paragraph", html)
        self.assertNotIn("Old heading", html)


class CustomPageCtaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="staff.cta", password="StrongPass123!", is_staff=True
        )
        cls.page = CustomPage.objects.create(
            title="CTA test page", slug="cta-test-page", status=CustomPage.Status.PUBLISHED
        )

    def setUp(self):
        self.client.force_login(self.staff)

    def _page_post_data(self):
        page = self.page
        data = {
            "title": page.title,
            "slug": page.slug,
            "eyebrow": page.eyebrow,
            "subtitle": page.subtitle,
            "hero_style": page.hero_style,
            "hero_background_color": page.hero_background_color,
            "hero_image_alt": page.hero_image_alt,
            "body": page.body,
            "status": page.status,
            "show_in_nav": "on" if page.show_in_nav else "",
            "nav_menu": page.nav_menu,
            "nav_label": page.nav_label,
            "order": str(page.order),
            "sections-TOTAL_FORMS": "0",
            "sections-INITIAL_FORMS": "0",
            "sections-MIN_NUM_FORMS": "0",
            "sections-MAX_NUM_FORMS": "40",
        }
        return data

    def _cta_post_data(self, prefix="cta-0-", initial=False):
        data = {
            "cta-TOTAL_FORMS": "1",
            "cta-INITIAL_FORMS": "1" if initial else "0",
            "cta-MIN_NUM_FORMS": "0",
            "cta-MAX_NUM_FORMS": "10",
        }
        if initial:
            data[prefix + "id"] = str(self.page.cta_boxes.get().pk)
        for key, value in DEFAULT_CTA.items():
            if key == "show_buttons":
                continue
            data[prefix + key] = ("on" if value else "") if isinstance(value, bool) else str(value)
        return data

    def test_default_box_is_offered_on_new_page(self):
        response = self.client.get(reverse("dashboard:custom_page_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="cta-0-title"')
        self.assertContains(response, "Brighter Future")

    def test_default_box_is_offered_for_page_without_one(self):
        response = self.client.get(
            reverse("dashboard:custom_page_edit", kwargs={"pk": self.page.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="cta-0-title"')
        self.assertEqual(self.page.cta_boxes.count(), 0)


    def test_adding_box_persists_and_reappears_in_editor(self):
        url = reverse("dashboard:custom_page_edit", kwargs={"pk": self.page.pk})
        data = self._page_post_data()
        data.update(self._cta_post_data())
        data["cta-0-title"] = "Our own CTA title"
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.page.cta_boxes.count(), 1)
        self.assertEqual(self.page.cta_boxes.get().title, "Our own CTA title")

        response = self.client.get(url)
        self.assertContains(response, "Our own CTA title")
        self.assertContains(response, 'name="cta-0-id"')

    def test_box_renders_on_public_page(self):
        CustomPageCta.objects.create(page=self.page, **{
            key: value for key, value in DEFAULT_CTA.items() if key != "show_buttons"
        })
        response = self.client.get(self.page.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Brighter Future")
        self.assertContains(response, DEFAULT_CTA["button1_label"])

    def test_mosaic_collage_follows_image_side_and_fits_the_box(self):
        section = CustomPageSection.objects.create(
            page=self.page,
            image_style=CustomPageSection.ImageStyle.COLLAGE,
            collage_layout=CustomPageSection.CollageLayout.MOSAIC,
            layout=CustomPageSection.Layout.IMAGE_LEFT,
            collage_image_1="sections/one.jpg",
            collage_image_2="sections/two.jpg",
            collage_image_3="sections/three.jpg",
        )
        url = self.page.get_absolute_url()
        html = self.client.get(url).content.decode()
        self.assertIn('class="grid h-72 w-full grid-cols-3 gap-2 sm:h-80"', html)
        self.assertIn("absolute inset-0 h-full w-full object-cover", html)
        self.assertNotIn("order-2", html)

        section.layout = CustomPageSection.Layout.IMAGE_RIGHT
        section.save(update_fields=["layout"])
        html = self.client.get(url).content.decode()
        self.assertIn("order-2", html)
        self.assertIn("order-1", html)

    def test_empty_sections_do_not_render_blank_space(self):
        CustomPageSection.objects.create(page=self.page, title="", body="")
        CustomPageCta.objects.create(page=self.page, **{
            key: value for key, value in DEFAULT_CTA.items() if key != "show_buttons"
        })
        response = self.client.get(self.page.get_absolute_url())
        html = response.content.decode()
        self.assertNotIn("padding:64px 0px 64px 0px", html)
        self.assertIn("rounded-[2.5rem]", html)

    def test_button_icons_are_saved_and_rendered(self):
        CustomPageSection.objects.create(
            page=self.page,
            title="Help us",
            body="Support our work.",
            button_label="Donate Now",
            button_url="/get-involved/donate/",
            button_icon="hands",
        )
        cta_defaults = {
            key: value for key, value in DEFAULT_CTA.items() if key != "show_buttons"
        }
        CustomPageCta.objects.create(page=self.page, button1_icon="heart", **cta_defaults)

        html = self.client.get(self.page.get_absolute_url()).content.decode()
        self.assertIn("Donate Now", html)
        self.assertIn("h-4 w-4 shrink-0", html)
        self.assertEqual(CustomPageCta.objects.get(page=self.page).button1_icon, "heart")

        editor = self.client.get(
            reverse("dashboard:custom_page_edit", kwargs={"pk": self.page.pk})
        ).content.decode()
        self.assertIn("data-icon-picker", editor)
        self.assertIn('name="cta-0-button1_icon"', editor)

    def test_ai_icon_suggestion_uses_a_valid_icon(self):
        response = self.client.post(
            reverse("dashboard:ai_suggest"),
            data=json.dumps({"action": "icon", "label": "Donate Now", "context": "Help children"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn(data["icon"], dict(ICON_CHOICES))
        self.assertTrue(data["reason"])

    def test_missing_management_data_does_not_falsely_report_success(self):
        url = reverse("dashboard:custom_page_edit", kwargs={"pk": self.page.pk})
        data = self._page_post_data()
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ManagementForm data is missing")
        self.assertEqual(self.page.cta_boxes.count(), 0)



class UniversalEditingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="staff.editor", password="StrongPass123!", is_staff=True
        )

    def setUp(self):
        self.client.force_login(self.staff)

    def test_staff_edits_page_field_and_website_reflects_it(self):
        fields = collect_fields("about/historia")[0]["fields"]
        path = next(item["path"] for item in fields if item["kind"] == "text")
        response = self.client.post(
            reverse("dashboard:page_edit", kwargs={"page_key": "about/historia"}),
            {f"text__{path}": "Edited history heading from staff portal"},
        )
        self.assertEqual(response.status_code, 302)
        public = self.client.get(reverse("core:about_history"))
        self.assertContains(public, "Edited history heading from staff portal")

    def test_staff_edits_global_text_and_website_reflects_it(self):
        item = SiteText.objects.get(key="home.brand")
        response = self.client.post(
            reverse("dashboard:site_text_edit", kwargs={"pk": item.pk}),
            {
                "key": item.key,
                "group": item.group,
                "sw": "HOCET EDITED",
                "en": "HOCET EDITED",
                "note": item.note,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(reverse("core:home")), "HOCET EDITED")

    def test_staff_reorders_and_hides_sections_on_public_page(self):
        url = reverse("dashboard:page_edit", kwargs={"page_key": "about/who-we-are"})
        response = self.client.post(
            url,
            {
                "section_order__0": "5",
                "section_order__1": "0",
                "section_visible__0": "on",
                "section_visible__1": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        html = self.client.get(reverse("core:about_who")).content.decode()
        first = html.index("We are Hananasif Orphanage Centre Trust Fund")
        second = html.index("Hananasif Orphanage Centre Trust Fund (HOCET) is an institution")
        self.assertLess(first, second)

        self.client.post(
            url,
            {
                "section_order__0": "5",
                "section_order__1": "0",
                "section_visible__0": "on",
            },
        )
        html = self.client.get(reverse("core:about_who")).content.decode()
        self.assertNotIn("We recognize that every child has unique abilities", html)

    def test_every_public_page_has_a_staff_editor(self):
        entries = _site_page_entries()
        self.assertGreater(len(entries), 70)
        for entry in entries:
            with self.subTest(page=entry["label"]):
                self.assertTrue(entry["edit_url"])

    def test_site_text_can_be_deleted_and_restored(self):
        item = SiteText.objects.get(key="contact.address")
        contact_url = reverse("core:contact")
        changed = "HOCET TRASH CHECK ADDRESS"
        self.client.post(
            reverse("dashboard:site_text_edit", kwargs={"pk": item.pk}),
            {
                "key": item.key,
                "group": item.group,
                "sw": changed,
                "en": changed,
                "note": item.note,
            },
        )
        self.assertContains(self.client.get(contact_url), changed)

        self.client.post(reverse("dashboard:site_text_delete", kwargs={"pk": item.pk}))
        self.assertFalse(SiteText.objects.filter(pk=item.pk).exists())
        self.assertTrue(SiteText.all_objects.get(pk=item.pk).is_deleted)
        self.assertNotContains(self.client.get(contact_url), changed)
        self.assertContains(self.client.get(reverse("dashboard:trash")), item.key)

        self.client.post(reverse("dashboard:site_text_restore", kwargs={"pk": item.pk}))
        self.assertTrue(SiteText.objects.filter(pk=item.pk).exists())
        self.assertContains(self.client.get(contact_url), changed)

    def test_builtin_page_can_be_removed_and_restored(self):
        fields = collect_fields("about/historia")[0]["fields"]
        path = next(item["path"] for item in fields if item["kind"] == "text")
        heading = "A HISTORY HEADING FOR REMOVAL CHECK"
        self.client.post(
            reverse("dashboard:page_edit", kwargs={"page_key": "about/historia"}),
            {f"text__{path}": heading},
        )
        public_url = reverse("core:about_history")
        self.assertContains(self.client.get(public_url), heading)

        self.client.post(
            reverse("dashboard:page_visibility_remove", kwargs={"page_key": "about/historia"})
        )
        self.assertEqual(self.client.get(public_url).status_code, 404)
        self.assertContains(self.client.get(reverse("dashboard:trash")), "about/historia")

        self.client.post(
            reverse("dashboard:page_visibility_restore", kwargs={"page_key": "about/historia"})
        )
        self.assertContains(self.client.get(public_url), heading)

    def test_page_section_can_be_added_deleted_and_restored(self):
        response = self.client.post(
            reverse("dashboard:page_section_create"),
            {
                "page_key": "about/who-we-are",
                "heading": "A section added by staff",
                "paragraphs": "First staff paragraph\nSecond staff paragraph",
                "image": "",
                "image_alt": "",
                "order": "99",
                "is_visible": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        section = PageExtraSection.objects.get(heading="A section added by staff")
        public_url = reverse("core:about_who")
        self.assertContains(self.client.get(public_url), "A section added by staff")
        self.assertContains(self.client.get(public_url), "Second staff paragraph")

        edited = "An edited section heading"
        self.client.post(
            reverse("dashboard:page_section_edit", kwargs={"pk": section.pk}),
            {
                "page_key": "about/who-we-are",
                "heading": edited,
                "paragraphs": "First staff paragraph\nSecond staff paragraph",
                "image": "",
                "image_alt": "",
                "order": "99",
                "is_visible": "on",
            },
        )
        self.assertContains(self.client.get(public_url), edited)

        self.client.post(
            reverse("dashboard:page_section_delete", kwargs={"pk": section.pk})
        )
        self.assertNotContains(self.client.get(public_url), edited)
        self.assertTrue(PageExtraSection.all_objects.get(pk=section.pk).is_deleted)
        self.assertContains(self.client.get(reverse("dashboard:trash")), edited)

        self.client.post(
            reverse("dashboard:page_section_restore", kwargs={"pk": section.pk})
        )
        self.assertContains(self.client.get(public_url), edited)
        self.assertContains(self.client.get(public_url), "Second staff paragraph")

    def test_all_editor_links_open_for_staff(self):
        for entry in _site_page_entries():
            with self.subTest(page=entry["label"]):
                response = self.client.get(entry["edit_url"])
                self.assertIn(response.status_code, (200, 302))

    def test_staff_can_create_delete_and_restore_a_page(self):
        data = {
            "title": "Staff created page",
            "slug": "staff-created-page",
            "eyebrow": "Get Involved",
            "subtitle": "A page created from the staff portal.",
            "hero_style": "image",
            "hero_background_color": "#0580c7",
            "hero_image_alt": "",
            "body": "Body text",
            "status": CustomPage.Status.PUBLISHED,
            "nav_menu": "none",
            "nav_label": "",
            "order": "0",
            "sections-TOTAL_FORMS": "0",
            "sections-INITIAL_FORMS": "0",
            "sections-MIN_NUM_FORMS": "0",
            "sections-MAX_NUM_FORMS": "40",
            "cta-TOTAL_FORMS": "0",
            "cta-INITIAL_FORMS": "0",
            "cta-MIN_NUM_FORMS": "0",
            "cta-MAX_NUM_FORMS": "10",
        }
        response = self.client.post(reverse("dashboard:custom_page_create"), data)
        self.assertEqual(response.status_code, 302)
        page = CustomPage.objects.get(slug="staff-created-page")
        public_url = page.get_absolute_url()
        self.assertContains(self.client.get(public_url), "Staff created page")
        self.assertContains(self.client.get(public_url), "Body text")

        response = self.client.post(
            reverse("dashboard:custom_page_delete", kwargs={"pk": page.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get(public_url).status_code, 404)
        self.assertContains(self.client.get(reverse("dashboard:trash")), "Staff created page")

        response = self.client.post(
            reverse("dashboard:restore", kwargs={"model_key": "page", "pk": page.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertNotContains(self.client.get(reverse("dashboard:trash")), "Staff created page")
        self.assertContains(self.client.get(public_url), "Staff created page")
        self.assertContains(self.client.get(public_url), "Body text")


class ContactFormEditorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="contact.editor", password="StrongPass123!", is_staff=True
        )

    def setUp(self):
        self.client.force_login(self.staff)

    @staticmethod
    def _management_data():
        fields = list(ContactFormField.objects.order_by("order", "pk"))
        recipients = list(ContactRecipient.objects.order_by("email"))
        data = {
            "form_fields-TOTAL_FORMS": str(len(fields) + 1),
            "form_fields-INITIAL_FORMS": str(len(fields)),
            "form_fields-MIN_NUM_FORMS": "0",
            "form_fields-MAX_NUM_FORMS": "30",
            "recipients-TOTAL_FORMS": str(len(recipients) + 1),
            "recipients-INITIAL_FORMS": str(len(recipients)),
            "recipients-MIN_NUM_FORMS": "0",
            "recipients-MAX_NUM_FORMS": "50",
            "contact_email": "info@hocet.or.tz",
        }
        for index, field in enumerate(fields):
            data[f"form_fields-{index}-id"] = str(field.pk)
            data[f"form_fields-{index}-key"] = field.key
            data[f"form_fields-{index}-label"] = field.label
            data[f"form_fields-{index}-placeholder"] = field.placeholder
            data[f"form_fields-{index}-field_type"] = field.field_type
            data[f"form_fields-{index}-order"] = str(field.order)
            if field.is_required:
                data[f"form_fields-{index}-is_required"] = "on"
            if field.is_active:
                data[f"form_fields-{index}-is_active"] = "on"
        for index, recipient in enumerate(recipients):
            data[f"recipients-{index}-id"] = str(recipient.pk)
            data[f"recipients-{index}-email"] = recipient.email
            if recipient.is_active:
                data[f"recipients-{index}-is_active"] = "on"
        data[f"form_fields-{len(fields)}-field_type"] = "text"
        data[f"form_fields-{len(fields)}-order"] = "0"
        data[f"form_fields-{len(fields)}-is_active"] = "on"
        data[f"recipients-{len(recipients)}-is_active"] = "on"
        return data, fields

    def test_contact_editor_exposes_form_and_delivery_controls(self):
        response = self.client.get(
            reverse("dashboard:page_edit", kwargs={"page_key": "contact"})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "form_fields-TOTAL_FORMS")
        self.assertContains(response, "recipients-TOTAL_FORMS")
        self.assertContains(response, "Add another field")
        self.assertContains(response, "Add another recipient")
        self.assertContains(response, "Send a test email")
        self.assertContains(response, "id_contact_email")
        self.assertContains(response, "id_contact_share_all")

    def test_staff_can_add_field_and_see_it_on_public_form(self):
        url = reverse("dashboard:page_edit", kwargs={"page_key": "contact"})
        data, fields = self._management_data()
        index = len(fields)
        data.update(
            {
                f"form_fields-{index}-key": "organisation",
                f"form_fields-{index}-label": "Organisation",
                f"form_fields-{index}-placeholder": "Your organisation",
                f"form_fields-{index}-field_type": "text",
                f"form_fields-{index}-order": "9",
                f"form_fields-{index}-is_active": "on",
            }
        )
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)

        field = ContactFormField.objects.get(key="organisation")
        self.assertTrue(field.is_active)
        public = self.client.get(reverse("core:contact"))
        self.assertContains(public, "Organisation")
        self.assertContains(public, "Your organisation")

        submitted = self.client.post(
            reverse("core:contact"),
            {
                "name": "Jane",
                "email": "jane@example.com",
                "phone": "",
                "subject": "Hello",
                "message": "A message",
                "organisation": "HOCET Foundation",
            },
        )
        self.assertEqual(submitted.status_code, 302)
        message = ContactMessage.objects.latest("pk")
        self.assertEqual(message.extra["organisation"], "HOCET Foundation")

        data, fields = self._management_data()
        for position, item in enumerate(fields):
            if item.key == "organisation":
                data.pop(f"form_fields-{position}-is_active", None)
        disabled = self.client.post(url, data)
        self.assertEqual(disabled.status_code, 302)
        self.assertFalse(ContactFormField.objects.get(key="organisation").is_active)
        self.assertNotContains(
            self.client.get(reverse("core:contact")), "Your organisation"
        )

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_contact_email_is_shared_with_hocet_addresses(self):
        site = SiteSettings.load()
        site.contact_email = "info@hocet.or.tz"
        site.contact_share_all = True
        site.save()
        ContactRecipient.objects.create(email="samweli@hocet.or.tz")
        User.objects.create_user(
            username="shared.staff", email="another@hocet.or.tz", password="StrongPass123!"
        )
        mail.outbox.clear()

        message = ContactMessage.objects.create(
            name="Jane",
            email="jane@example.com",
            subject="Question",
            message="Please help",
            extra={"organisation": "HOCET Foundation"},
        )
        sent = send_contact_email(message)
        self.assertEqual(sent, 1)
        recipients = set(mail.outbox[0].to)
        self.assertIn("info@hocet.or.tz", recipients)
        self.assertIn("samweli@hocet.or.tz", recipients)
        self.assertIn("another@hocet.or.tz", recipients)
        self.assertIn("Organisation: HOCET Foundation", mail.outbox[0].body)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_test_email_button_sends_and_reports_success(self):
        site = SiteSettings.load()
        site.contact_email = "info@hocet.or.tz"
        site.save()
        mail.outbox.clear()
        response = self.client.post(reverse("dashboard:contact_test_email"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        response = self.client.get(
            reverse("dashboard:page_edit", kwargs={"page_key": "contact"})
        )
        self.assertContains(response, "Test email sent to")


class SidebarNavigationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="sidebar.staff", password="StrongPass123!", is_staff=True
        )

    def setUp(self):
        self.client.force_login(self.staff)

    def test_sidebar_mirrors_public_website_menu(self):
        html = self.client.get(reverse("dashboard:home")).content.decode()
        self.assertNotIn("Website Menu", html)
        for label in (
            "Our History",
            "Mission & Vision",
            "Our Leadership",
            "Board of Trustees",
            "Legal & Registration",
            "Transparency",
            "Child Protection",
            "Our Impact",
            "Development Projects",
            "School Projects",
            "Donate Now",
        ):
            with self.subTest(label=label):
                self.assertIn(label, html)
        editor_urls = (
            reverse("dashboard:page_edit", kwargs={"page_key": "about/historia"}),
            reverse("dashboard:page_edit", kwargs={"page_key": "about/who-we-are"}),
            reverse("dashboard:page_edit", kwargs={"page_key": "about/dhamira-na-maono"}),
            reverse("dashboard:page_edit", kwargs={"page_key": "about/leadership"}),
            reverse("dashboard:page_edit", kwargs={"page_key": "about/board"}),
            reverse("dashboard:page_edit", kwargs={"page_key": "about/legal"}),
            reverse("dashboard:page_edit", kwargs={"page_key": "transparency"}),
            reverse("dashboard:safeguarding_policy_edit"),
            reverse("dashboard:page_edit", kwargs={"page_key": "impact"}),
            reverse("dashboard:child_welfare_edit"),
            reverse("dashboard:education_support_edit"),
            reverse("dashboard:health_nutrition_edit"),
            reverse("dashboard:community_outreach_edit"),
            reverse("dashboard:project_list"),
        )
        for url in editor_urls:
            with self.subTest(url=url):
                self.assertIn(url, html)

    def test_staff_added_navigation_item_appears_in_sidebar(self):
        item = NavItem.objects.create(
            label="Community Forum",
            menu="about",
            url="/community-forum/",
            order=99,
        )
        html = self.client.get(reverse("dashboard:home")).content.decode()
        self.assertIn("Community Forum", html)
        self.assertIn(reverse("dashboard:nav_edit", kwargs={"pk": item.pk}), html)

    def test_sidebar_dropdown_script_keeps_ancestors_open(self):
        script = (
            Path(settings.BASE_DIR)
            / "static"
            / "vendor"
            / "trendyadmin"
            / "js"
            / "dashboard.js"
        ).read_text(encoding="utf-8")
        self.assertIn("function setSubmenuOpen", script)
        self.assertNotIn('querySelectorAll(".sidebar .nav-submenu.show")', script)


class PageImageEditingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="image.editor", password="StrongPass123!", is_staff=True
        )

    def setUp(self):
        self.client.force_login(self.staff)

    def test_every_text_section_has_an_image_slot(self):
        groups = collect_fields("about/dhamira-na-maono")
        paths = {field["path"] for group in groups for field in group["fields"]}
        self.assertIn("image", paths)
        self.assertIn("intro.image", paths)
        self.assertIn("cards.items.0.image", paths)
        self.assertIn("cards.items.1.image", paths)
        self.assertIn("values.items.0.image", paths)

        groups = collect_fields("gallery")
        paths = {field["path"] for group in groups for field in group["fields"]}
        self.assertIn("gallery.items.0.image", paths)

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_staff_can_upload_and_remove_a_card_image(self):
        url = reverse("dashboard:page_edit", kwargs={"page_key": "about/dhamira-na-maono"})
        buffer = BytesIO()
        Image.new("RGB", (4, 4), "blue").save(buffer, format="PNG")
        upload = SimpleUploadedFile(
            "mission-card.png", buffer.getvalue(), content_type="image/png"
        )
        response = self.client.post(url, {"image__cards.items.0.image": upload})
        self.assertEqual(response.status_code, 302)
        override = PageContentOverride.objects.get(
            page_key="about/dhamira-na-maono", path="cards.items.0.image"
        )
        self.assertTrue(override.image.name.startswith("pages/"))

        public = self.client.get(reverse("core:about_mission"))
        self.assertContains(public, override.image.url)

        response = self.client.post(url, {"clear__cards.items.0.image": "on"})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            PageContentOverride.objects.filter(
                page_key="about/dhamira-na-maono", path="cards.items.0.image"
            ).exists()
        )
        self.assertNotContains(
            self.client.get(reverse("core:about_mission")), override.image.url
        )

    def test_editor_shows_remove_image_control_for_each_image(self):
        html = self.client.get(
            reverse("dashboard:page_edit", kwargs={"page_key": "about/dhamira-na-maono"})
        ).content.decode()
        self.assertIn("clear__cards.items.0.image", html)
        self.assertIn("clear__intro.image", html)
        self.assertIn("Remove this image and use the default", html)


class ContactInboxTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(
            username="inbox.staff", password="StrongPass123!", is_staff=True
        )

    def setUp(self):
        self.client.force_login(self.staff)

    def test_inbox_filters_stars_and_bulk_read(self):
        first = ContactMessage.objects.create(
            name="Asha", email="asha@example.com", subject="First", message="Hello one"
        )
        second = ContactMessage.objects.create(
            name="Juma", email="juma@example.com", subject="Second", message="Hello two"
        )
        response = self.client.get(reverse("dashboard:contact_list"))
        self.assertContains(response, "Mark all as read")
        self.assertContains(response, "Starred only")
        self.assertNotContains(response, "Mark as New")
        self.assertContains(response, 'class="msg-star ')
        self.assertNotContains(response, 'btn-outline-warning" title="Star this message"')
        self.assertNotContains(response, "<th>Message</th>")

        response = self.client.post(
            reverse("dashboard:contact_star", kwargs={"pk": first.pk})
        )
        self.assertEqual(response.status_code, 302)
        first.refresh_from_db()
        self.assertTrue(first.is_starred)
        self.assertContains(
            self.client.get(reverse("dashboard:contact_list")),
            "ph ph-star ph-fill",
        )

        response = self.client.get(reverse("dashboard:contact_list") + "?starred=1")
        self.assertEqual(
            [item.pk for item in response.context["contacts"]], [first.pk]
        )

        response = self.client.post(reverse("dashboard:contact_mark_all_read"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(ContactMessage.objects.filter(is_read=False).exists())

    def test_inbox_is_paginated(self):
        for index in range(30):
            ContactMessage.objects.create(
                name="Person %d" % index,
                email="person%d@example.com" % index,
                subject="Subject %d" % index,
                message="Message %d" % index,
            )
        response = self.client.get(reverse("dashboard:contact_list"))
        self.assertEqual(len(response.context["contacts"]), 5)
        self.assertContains(response, "1 of 6")
        self.assertTrue(response.context["page_obj"].has_other_pages)
        self.assertContains(response, "pb-paginator")
        page_two = self.client.get(reverse("dashboard:contact_list") + "?page=2")
        self.assertEqual(page_two.status_code, 200)

    def test_header_dropdowns_show_three_latest_only(self):
        for index in range(6):
            ContactMessage.objects.create(
                name="Sender %d" % index,
                email="sender%d@example.com" % index,
                subject="Subject %d" % index,
                message="Message %d" % index,
            )
        response = self.client.get(reverse("dashboard:contact_list"))
        html = response.content.decode()
        self.assertIn("new messages in total", html)
        self.assertEqual(html.count('class="message-item unread"'), 3)


