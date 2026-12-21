import os
import tempfile

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.core.models import HomeText, ImpactStat, Program, Report, SiteSettings, Video

User = get_user_model()


class InstitutionalPublicPagesTests(TestCase):
    def test_new_pages_render(self):
        names = [
            "core:about_who",
            "core:about_leadership",
            "core:about_board",
            "core:about_legal",
            "core:work",
            "core:impact",
            "core:transparency",
            "core:safeguarding",
            "core:school_academics",
            "core:school_teaching",
            "core:school_student_life",
            "core:school_admissions",
            "core:school_calendar",
            "core:partner",
            "core:fundraising",
            "core:announcements",
            "core:success_stories",
            "core:photo_gallery",
            "core:video_gallery",
        ]
        for name in names:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_program_detail_pages_render(self):
        for program in Program.objects.all():
            with self.subTest(program=program.slug):
                self.assertEqual(
                    self.client.get(program.get_absolute_url()).status_code, 200
                )

    def test_homepage_copy_and_navigation(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        for text in (
            "Empowering Vulnerable Children.",
            "At HOCET, we believe every child deserves to learn, grow, and build a brighter future through education, care, and community support.",
            "Support Our Work",
            "Discover Our Mission",
            'href="/get-involved/our-school/"',
            "Our Commitment",
            "Our Core Values",
            "Compassion",
            "Be Part of a Child&#x27;s Brighter Future.",
        ):
            with self.subTest(text=text):
                self.assertContains(response, text)
        for label in (
            "Our History",
            "Who We Are",
            "Board of Trustees",
            "Child Welfare",
            "News &amp; Events",
            "Photo Gallery",
            "Staff Login",
            "Annual Reports",
        ):
            with self.subTest(label=label):
                self.assertContains(response, label)

    def test_donations_and_transparency_copy(self):
        donate = self.client.get(reverse("core:donate"))
        self.assertContains(donate, "Why Your Support Matters")
        self.assertContains(donate, "How Donations Are Accounted For")
        self.assertContains(donate, "+255 784 396 560")

        transparency = self.client.get(reverse("core:transparency"))
        self.assertContains(transparency, "Building Trust Through Accountability")

    def test_gallery_pages_are_paginated(self):
        for index in range(14):
            Video.objects.create(
                title="Gallery video %d" % index,
                video_url="https://youtu.be/abc123",
                status=Video.Status.PUBLISHED,
            )
        response = self.client.get(reverse("core:video_gallery"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["videos"]), 12)
        self.assertContains(response, "1 of 2")
        second = self.client.get(reverse("core:video_gallery") + "?page=2")
        self.assertEqual(len(second.context["videos"]), 2)

    def test_seed_data(self):
        self.assertEqual(ImpactStat.objects.count(), 3)
        self.assertEqual(Program.objects.count(), 5)
        self.assertTrue(Program.objects.filter(slug="child-welfare").exists())


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(prefix="hocet-tests-"))
class InstitutionalDashboardTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="institutional-staff", password="test-pass", is_staff=True
        )
        self.client.force_login(self.staff)

    def test_management_pages_render(self):
        for name in (
            "dashboard:report_list",
            "dashboard:report_create",
            "dashboard:impact_list",
            "dashboard:impact_create",
            "dashboard:program_list",
            "dashboard:program_create",
        ):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_report_upload_with_pdf(self):
        pdf = SimpleUploadedFile(
            "annual-2026.pdf", b"%PDF-1.4 sample", content_type="application/pdf"
        )
        response = self.client.post(
            reverse("dashboard:report_create"),
            {
                "title": "Annual Report 2026",
                "title_en": "Annual Report 2026",
                "slug": "annual-report-2026",
                "category": Report.Category.ANNUAL,
                "year": 2026,
                "summary": "Ripoti ya mwaka.",
                "summary_en": "Annual report summary.",
                "document": pdf,
                "order": 1,
                "is_published": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        report = Report.objects.get(slug="annual-report-2026")
        self.assertTrue(report.document.name.startswith("reports/"))
        page = self.client.get(reverse("core:transparency"))
        self.assertContains(page, "Annual Report 2026")

    def test_impact_and_program_can_be_edited(self):
        stat = ImpactStat.objects.first()
        response = self.client.post(
            reverse("dashboard:impact_edit", kwargs={"pk": stat.pk}),
            {
                "label": stat.label,
                "label_en": stat.label_en,
                "value": "750+",
                "description": "Maelezo.",
                "description_en": "Description.",
                "icon": "users",
                "order": stat.order,
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        stat.refresh_from_db()
        self.assertEqual(stat.value, "750+")

        program = Program.objects.first()
        response = self.client.post(
            reverse("dashboard:program_edit", kwargs={"pk": program.pk}),
            {
                "title": program.title,
                "title_en": program.title_en,
                "slug": program.slug,
                "subtitle": "Muhtasari.",
                "subtitle_en": "Updated subtitle.",
                "image_alt": "HOCET program",
                "objectives": "Malengo.",
                "objectives_en": "Objectives.",
                "beneficiaries": "Wanufaika.",
                "beneficiaries_en": "Beneficiaries.",
                "activities": "Shughuli.",
                "activities_en": "Activities.",
                "achievements": "Mafanikio.",
                "achievements_en": "Achievements.",
                "order": program.order,
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        program.refresh_from_db()
        self.assertEqual(program.subtitle_en, "Updated subtitle.")


class ContactDetailsTests(TestCase):
    def test_institute_phone_and_email_are_used_everywhere(self):
        site = SiteSettings.load()
        self.assertEqual(site.phone, "+255 784 396 560")
        self.assertEqual(site.email, "info@hocet.or.tz")
        self.assertEqual(site.contact_email, "info@hocet.or.tz")

        values = {row.key: row.value for row in HomeText.objects.all()}
        self.assertEqual(values["contact_phone"], "+255 784 396 560")
        self.assertEqual(values["contact_email"], "info@hocet.or.tz")
        self.assertEqual(values["contact_phone_href"], "tel:+255784396560")
        self.assertEqual(values["contact_email_href"], "mailto:info@hocet.or.tz")
        self.assertEqual(values["payment_whatsapp_url"], "https://wa.me/255784396560")

        for url in (reverse("core:contact"), reverse("core:home")):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, "+255 784 396 560")
                self.assertContains(response, "info@hocet.or.tz")

    def test_smtp_settings_use_the_institute_mail_account(self):
        self.assertEqual(settings.EMAIL_HOST, "mail.hocet.or.tz")
        self.assertEqual(settings.EMAIL_PORT, 587)
        self.assertTrue(settings.EMAIL_USE_TLS)
        self.assertEqual(settings.EMAIL_HOST_USER, "info@hocet.or.tz")
        self.assertEqual(settings.EMAIL_HOST_PASSWORD, os.getenv("EMAIL_HOST_PASSWORD", ""))
        self.assertEqual(settings.DEFAULT_FROM_EMAIL, "HOCET Website <info@hocet.or.tz>")
