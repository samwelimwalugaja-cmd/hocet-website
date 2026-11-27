import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.core.models import CustomPage, PageContentOverride, PageExtraSection

from .models import PageBuilderDesign


class PageBuilderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.staff = User.objects.create_user(
            username="builder.staff", password="StrongPass123!", is_staff=True
        )
        cls.outsider = User.objects.create_user(
            username="builder.outsider", password="StrongPass123!"
        )

    def _url(self, target_type="standard", target_key="about/historia"):
        return reverse(
            "pagebuilder:edit",
            kwargs={"target_type": target_type, "target_key": target_key},
        )

    def test_builder_requires_staff_login(self):
        response = self.client.get(self._url())
        self.assertEqual(response.status_code, 302)
        self.assertIn("/dashboard/login/", response["Location"])
        self.client.force_login(self.outsider)
        self.assertEqual(self.client.get(self._url()).status_code, 403)

    def test_builder_opens_with_intro_and_publish_button(self):
        self.client.force_login(self.staff)
        response = self.client.get(self._url())
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn("Welcome to HOCET Page Builder", html)
        self.assertIn("Publish", html)
        self.assertIn('id="pb-draft"', html)
        self.assertIn("pb-intro-loader", html)
        design = PageBuilderDesign.objects.get(target_type="standard", target_key="about/historia")
        self.assertTrue(design.draft["sections"])

    def test_save_and_publish(self):
        self.client.force_login(self.staff)
        url = self._url()
        self.client.get(url)
        draft = {
            "sections": [
                {
                    "id": "intro",
                    "title": "Introduction",
                    "visible": True,
                    "style": {"padding_top": 96, "background": "#eaf6fd"},
                    "items": [
                        {
                            "id": "intro-heading",
                            "kind": "heading",
                            "label": "Heading",
                            "value": "A new heading from the builder",
                            "path": "intro.heading",
                            "model": "",
                            "model_pk": "",
                            "field": "",
                            "url_field": "",
                            "url": "",
                            "alt": "",
                            "level": 2,
                        }
                    ],
                }
            ],
            "page_style": {"accent_color": "#0580c7"},
        }
        save_url = reverse(
            "pagebuilder:save",
            kwargs={"target_type": "standard", "target_key": "about/historia"},
        )
        response = self.client.post(
            save_url, data=json.dumps({"draft": draft}), content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])

        publish_url = reverse(
            "pagebuilder:publish",
            kwargs={"target_type": "standard", "target_key": "about/historia"},
        )
        response = self.client.post(
            publish_url, data=json.dumps({"draft": draft}), content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])
        override = PageContentOverride.objects.get(
            page_key="about/historia", path="intro.heading"
        )
        self.assertEqual(override.value, "A new heading from the builder")
        design = PageBuilderDesign.objects.get(
            target_type="standard", target_key="about/historia"
        )
        self.assertIsNotNone(design.published_at)
        self.assertEqual(design.published["sections"][0]["style"]["padding_top"], 96)
        from .views import build_published_css

        css = build_published_css()
        self.assertIn('body[data-pb-page="standard:about/historia"]', css)
        self.assertIn("padding-top:96px", css)

    def test_publish_points_creates_extra_section(self):
        self.client.force_login(self.staff)
        self.client.get(self._url())
        draft = {
            "sections": [
                {
                    "id": "intro",
                    "title": "Intro",
                    "visible": True,
                    "style": {},
                    "items": [
                        {
                            "id": "points-1",
                            "kind": "points",
                            "label": "Points",
                            "value": '["Education", "Health", "Shelter"]',
                            "path": "",
                            "model": "",
                            "model_pk": "",
                            "field": "",
                            "url_field": "",
                            "url": "",
                            "alt": "",
                            "level": 2,
                        }
                    ],
                }
            ],
            "page_style": {},
        }
        publish_url = reverse(
            "pagebuilder:publish",
            kwargs={"target_type": "standard", "target_key": "about/historia"},
        )
        response = self.client.post(
            publish_url, data=json.dumps({"draft": draft}), content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        extra = PageExtraSection.objects.get(
            page_key="about/historia", heading="Points from builder"
        )
        self.assertEqual(extra.paragraphs, "Education\nHealth\nShelter")
        public = self.client.get(reverse("core:about_history")).content.decode()
        self.assertIn("Education", public)
        self.assertIn("Shelter", public)

    def test_upload_requires_staff(self):
        url = reverse("pagebuilder:upload")
        self.assertEqual(self.client.post(url).status_code, 302)

    def test_builder_opens_for_every_page_type(self):
        self.client.force_login(self.staff)
        page = CustomPage.objects.create(
            title="Builder test page",
            slug="builder-test-page",
            status=CustomPage.Status.PUBLISHED,
        )
        targets = [
            ("home", "home"),
            ("standard", "about/historia"),
            ("standard", "contact"),
            ("standard", "programs/elimu-bure"),
            ("custom", str(page.pk)),
        ]
        for target_type, target_key in targets:
            with self.subTest(target=target_type + ":" + target_key):
                response = self.client.get(self._url(target_type, target_key))
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                self.assertIn("HOCET Builder", html)
                self.assertIn("pb-frame", html)
                self.assertIn("pb=1", html)
                self.assertNotIn("pb-panel-right", html)
                self.assertNotIn("Save draft", html)
                self.assertIn('id="pb-draft" type="application/json"', html)
                start = html.index('id="pb-draft" type="application/json">') + len(
                    'id="pb-draft" type="application/json">'
                )
                end = html.index("</script>", start)
                payload = json.loads(html[start:end])
                self.assertIsInstance(payload, dict)
                self.assertIsInstance(payload["sections"], list)
                self.assertTrue(payload["sections"])

    def test_public_page_can_be_framed_by_the_builder(self):
        response = self.client.get("/")
        self.assertEqual(response.get("X-Frame-Options"), "SAMEORIGIN")

    def test_public_page_in_edit_mode_shows_builder_tools(self):
        self.client.force_login(self.staff)
        response = self.client.get("/?pb=1")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "pb-hovered")
        self.assertContains(response, "pb-float-toolbar")
        self.assertContains(response, "pb-section-edit")
        self.assertContains(response, "pb-editing")
        normal = self.client.get("/")
        self.assertNotContains(normal, "pb-float-toolbar")

    def test_launch_button_is_on_page_editors(self):
        self.client.force_login(self.staff)
        pages = [
            reverse("dashboard:page_edit", kwargs={"page_key": "about/historia"}),
            reverse("dashboard:homepage"),
        ]
        for url in pages:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Edit with page builder")
