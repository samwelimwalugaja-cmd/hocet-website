import json
from datetime import datetime as real_datetime
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from apps.core.models import ChatbotQuestion, ChatbotSettings, FAQ

from .gemini_utils import GeminiServiceError, build_prompt, is_configured
from .matching import find_best_match, remember_answer
from .openai_utils import (
    ChatServiceError,
    DECLINE_EN,
    DECLINE_SW,
    build_context,
    build_system_prompt,
    detect_language,
    load_knowledge_base,
)
from .text_utils import normalize_text


class LanguageDetectionTests(SimpleTestCase):
    def test_detects_swahili_and_english(self):
        cases = {
            "HOCET ni nini?": "sw",
            "Hoct ni ktu gan": "sw",
            "Nifundishe kutengeneza chapati": "sw",
            "What is HOCET?": "en",
            "Wat is hocet": "en",
            "Who won the world cup?": "en",
            "Tell me about the school projects": "en",
            "HOCET": "en",
        }
        for message, expected in cases.items():
            with self.subTest(message=message):
                self.assertEqual(detect_language(message), expected)


class TextNormalizationTests(SimpleTestCase):
    def test_normalize_text(self):
        self.assertEqual(
            normalize_text("  HOCET, ni KITU gani?!  "), "hocet ni kitu gani"
        )
        self.assertEqual(normalize_text("Hoct ni ktu gan"), "hoct ni ktu gan")


class KnowledgeBaseTests(SimpleTestCase):
    def test_knowledge_base_loads_real_facts(self):
        blocks = load_knowledge_base()
        self.assertTrue(blocks)
        context = build_context(blocks)
        for fact in (
            "Hezekia Mwalugaja",
            "2002",
            "Kujali International",
            "20,000 Tsh/month",
            "250 egg-laying chickens",
            "+255 784 396 560",
            "+255 712 396 560",
            "+255 673 292 994",
            "info@hocet.or.tz",
        ):
            with self.subTest(fact=fact):
                self.assertIn(fact, context)

    def test_prompts_contain_strict_boundaries(self):
        english_prompt = build_system_prompt("en", "CONTEXT")

        self.assertIn(DECLINE_EN, english_prompt)
        self.assertIn("Reply ONLY in English", english_prompt)
        self.assertIn("HOCET Head Office", english_prompt)
        self.assertIn("HOCET Secondary School", english_prompt)
        self.assertIn("LAST message", english_prompt)

    def test_swahili_prompt_replies_in_swahili(self):
        prompt = build_system_prompt("sw", "CONTEXT")
        self.assertIn(DECLINE_SW, prompt)
        self.assertIn("Jibu KWA KISWAHILI TU", prompt)


class FuzzyMatchingTests(TestCase):
    def setUp(self):
        self.sw_faq = FAQ.objects.create(
            question="HOCET ni kitu gani?",
            answer="HOCET ni taasisi iliyoanzishwa mwaka 2002.",
            language=FAQ.Language.SWAHILI,
        )
        self.en_faq = FAQ.objects.create(
            question="What is HOCET?",
            answer="HOCET is an organisation founded in 2002.",
            language=FAQ.Language.ENGLISH,
        )

    def test_typo_matches_swahili_faq_above_threshold(self):
        faq, score = find_best_match("Hoct ni ktu gan", "sw")
        self.assertEqual(faq.pk, self.sw_faq.pk)
        self.assertGreaterEqual(score, 80)

    def test_typo_matches_english_faq_above_threshold(self):
        faq, score = find_best_match("Wat is hocet", "en")
        self.assertEqual(faq.pk, self.en_faq.pk)
        self.assertGreaterEqual(score, 80)

    def test_partial_substring_does_not_win(self):
        FAQ.objects.create(
            question="Barua pepe ya HOCET ni gani?",
            answer="info@hocet.or.tz",
            language=FAQ.Language.SWAHILI,
        )
        faq, score = find_best_match("Hoct ni ktu gan", "sw")
        self.assertEqual(faq.pk, self.sw_faq.pk)
        self.assertGreaterEqual(score, 80)

    def test_unrelated_question_does_not_match(self):
        faq, score = find_best_match("Who won the world cup?", "en")
        self.assertIsNone(faq)
        self.assertLess(score, 80)

    def test_match_falls_back_to_the_other_language(self):
        faq, score = find_best_match("What is HOCET?", "sw")
        self.assertEqual(faq.pk, self.en_faq.pk)
        self.assertGreaterEqual(score, 80)

    def test_inactive_faq_is_still_searchable(self):
        self.sw_faq.is_active = False
        self.sw_faq.save(update_fields=["is_active"])
        faq, _score = find_best_match("HOCET ni kitu gani?", "sw")
        self.assertEqual(faq.pk, self.sw_faq.pk)

    def test_deleted_faq_is_ignored(self):
        self.sw_faq.soft_delete()
        faq, _score = find_best_match("HOCET ni kitu gani?", "sw")
        self.assertIsNone(faq)

    def test_remember_answer_updates_instead_of_duplicating(self):
        remember_answer("Where is HOCET?", "Hananasif, Dar es Salaam.", "en")
        remember_answer("Where is HOCET?", "Hananasif, Kinondoni, Dar es Salaam.", "en")
        saved = FAQ.objects.filter(question="Where is HOCET?", language="en")
        self.assertEqual(saved.count(), 1)
        self.assertIn("Kinondoni", saved.get().answer)
        self.assertEqual(saved.get().source, FAQ.Source.OPENAI)


class ChatAPITests(TestCase):
    def _post(self, message, **extra):
        payload = {"message": message}
        payload.update(extra)
        return self.client.post(
            "/chatwidget/api/",
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_local_faq_answers_without_openai(self):
        FAQ.objects.create(
            question="HOCET ni kitu gani?",
            answer="HOCET ni taasisi iliyoanzishwa mwaka 2002.",
            language=FAQ.Language.SWAHILI,
        )
        with patch(
            "chatwidget.views.get_openai_response",
            side_effect=AssertionError("OpenAI must not be called"),
        ):
            response = self._post("Hoct ni ktu gan")

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["source"], "knowledge_base")
        self.assertEqual(data["language"], "sw")
        self.assertEqual(data["reply"], "HOCET ni taasisi iliyoanzishwa mwaka 2002.")
        self.assertEqual(FAQ.objects.get(question="HOCET ni kitu gani?").hit_count, 1)

    @patch("chatwidget.views.get_openai_response")
    def test_openai_fallback_is_cached_for_next_time(self, mock_response):
        mock_response.return_value = "HOCET was founded in 2002."

        first = self._post("When was HOCET founded?")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["source"], "openai")
        self.assertEqual(first.json()["language"], "en")
        self.assertEqual(mock_response.call_count, 1)

        learned = FAQ.objects.get(source=FAQ.Source.OPENAI)
        self.assertEqual(learned.question, "When was HOCET founded?")
        self.assertEqual(learned.answer, "HOCET was founded in 2002.")
        self.assertEqual(learned.language, "en")

        second = self._post("When was HOCET founded?")
        self.assertEqual(second.json()["source"], "knowledge_base")
        self.assertEqual(mock_response.call_count, 1)

    @patch("chatwidget.views.get_openai_response")
    def test_declines_are_not_learned(self, mock_response):
        mock_response.return_value = DECLINE_EN
        response = self._post("Who won the world cup?")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(FAQ.objects.count(), 0)

    @patch("chatwidget.views.get_openai_response", return_value="HOCET is in Tanzania.")
    def test_api_passes_detected_language_and_history(self, mock_response):
        response = self._post(
            "What is HOCET?",
            history=[{"role": "assistant", "content": "Habari! Karibu HOCET."}],
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["language"], "en")
        self.assertEqual(mock_response.call_args.kwargs["language"], "en")
        history = mock_response.call_args.kwargs["history"]
        self.assertEqual(history[0]["content"], "Habari! Karibu HOCET.")

    @patch(
        "chatwidget.views.get_openai_response",
        side_effect=ChatServiceError("rate_limited"),
    )
    def test_api_returns_friendly_error_when_openai_fails(self, _mock_response):
        with self.assertLogs("chatbot_errors", level="ERROR") as captured:
            response = self._post("What is HOCET?")
        self.assertEqual(response.status_code, 503)
        data = response.json()
        self.assertIn("Sorry", data["error"])
        self.assertEqual(data["retry_label"], "Try again")
        self.assertEqual(data["contact_label"], "Contact us")
        self.assertEqual(data["contact_url"], "/contact/")
        self.assertTrue(any("rate_limited" in line for line in captured.output))

    @patch(
        "chatwidget.views.get_openai_response",
        side_effect=ChatServiceError("authentication_failed"),
    )
    def test_api_returns_swahili_error_for_swahili_question(self, _mock_response):
        response = self._post("HOCET ni kitu gani?")
        self.assertEqual(response.status_code, 503)
        data = response.json()
        self.assertIn("Samahani", data["error"])
        self.assertIn("ukurasa wa Contact", data["error"])
        self.assertEqual(data["retry_label"], "Jaribu tena")
        self.assertEqual(data["contact_label"], "Wasiliana nasi")


    def test_conversation_is_remembered_in_the_session(self):
        FAQ.objects.create(
            question="HOCET ni kitu gani?",
            answer="HOCET ni taasisi ya watoto.",
            language=FAQ.Language.SWAHILI,
        )
        self._post("HOCET ni kitu gani?")
        history = self.client.session["hocet_chat_history"]
        self.assertEqual(
            history[0], {"role": "user", "content": "HOCET ni kitu gani?"}
        )
        self.assertEqual(history[1]["role"], "assistant")

    @patch(
        "chatwidget.views.get_openai_response",
        return_value="HOCET was founded in 2002.",
    )
    def test_session_history_is_sent_to_openai(self, mock_response):
        self._post("Greetings from a visitor")
        self._post("Tell me more about that")
        history = mock_response.call_args.kwargs["history"]
        self.assertTrue(
            any(
                turn["role"] == "user"
                and turn["content"] == "Greetings from a visitor"
                for turn in history
            )
        )
        self.assertTrue(any(turn["role"] == "assistant" for turn in history))


class ChatWidgetTemplateTests(TestCase):
    def test_widget_exposes_typing_delay(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'data-typing-delay="1200"')


class StaffFaqDashboardTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="faq.staff", password="testpass123", is_staff=True
        )
        self.client.force_login(self.user)

    def test_staff_can_create_edit_and_delete_faq(self):
        list_url = reverse("dashboard:chatbot_faq_list")
        self.assertEqual(self.client.get(list_url).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:chatbot_faq_create")).status_code, 200)

        response = self.client.post(
            reverse("dashboard:chatbot_faq_create"),
            {
                "question": "HOCET iko wapi?",
                "answer": "HOCET iko Hananasif, Dar es Salaam.",
                "language": "sw",
                "source": FAQ.Source.MANUAL,
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        faq = FAQ.objects.get(question="HOCET iko wapi?")
        self.assertEqual(faq.language, "sw")

        edit_url = reverse("dashboard:chatbot_faq_edit", kwargs={"pk": faq.pk})
        self.assertEqual(self.client.get(edit_url).status_code, 200)
        response = self.client.post(
            edit_url,
            {
                "question": "HOCET iko wapi?",
                "answer": "HOCET iko Hananasif, Kinondoni, Dar es Salaam.",
                "language": "sw",
                "source": FAQ.Source.MANUAL,
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        faq.refresh_from_db()
        self.assertIn("Kinondoni", faq.answer)

        delete_url = reverse("dashboard:chatbot_faq_delete", kwargs={"pk": faq.pk})
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(FAQ.objects.filter(pk=faq.pk).exists())
        self.assertTrue(FAQ.all_objects.get(pk=faq.pk).is_deleted)


class GeminiAssistantTests(TestCase):
    def _post(self, message, **extra):
        payload = {"message": message}
        payload.update(extra)
        return self.client.post(
            "/chatwidget/api/",
            data=json.dumps(payload),
            content_type="application/json",
        )

    @override_settings(GEMINI_API_KEY="test-key")
    @patch(
        "chatwidget.views.get_gemini_response",
        return_value="HOCET was founded in 2002.",
    )
    def test_gemini_is_used_and_answer_is_learned(self, mock_gemini):
        FAQ.objects.create(
            question="What is the HOCET mission?",
            answer="To empower orphaned children.",
            language=FAQ.Language.ENGLISH,
        )
        response = self._post("How does the poultry project work?")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["source"], "gemini")
        self.assertEqual(data["reply"], "HOCET was founded in 2002.")
        self.assertEqual(mock_gemini.call_count, 1)
        kwargs = mock_gemini.call_args.kwargs
        self.assertIn("What is the HOCET mission?", kwargs["context"])
        self.assertEqual(kwargs["language"], "en")
        self.assertTrue(
            ChatbotQuestion.objects.filter(source="gemini").exists()
        )
        self.assertTrue(FAQ.objects.filter(source=FAQ.Source.OPENAI).exists())

    @override_settings(GEMINI_API_KEY="test-key")
    @patch(
        "chatwidget.views.get_gemini_response",
        side_effect=GeminiServiceError("api_error"),
    )
    @patch(
        "chatwidget.views.get_openai_response",
        return_value="OpenAI fallback answer.",
    )
    def test_openai_is_used_when_gemini_fails(self, mock_openai, mock_gemini):
        response = self._post("Tell me about the school please")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["source"], "openai")
        mock_openai.assert_called_once()

    def test_prompt_contains_context_and_language_rules(self):
        prompt = build_prompt("HOCET prompt", "Q: What is HOCET?\nA: A charity.", "sw")
        self.assertIn("Kiswahili", prompt)
        self.assertIn("Q: What is HOCET?", prompt)
        self.assertIn("ONLY", prompt)

    def test_gemini_is_not_configured_without_key(self):
        with override_settings(GEMINI_API_KEY=""):
            self.assertFalse(is_configured())

    def test_staff_can_edit_chatbot_settings(self):
        staff = get_user_model().objects.create_user(
            username="chat.settings.staff", password="testpass123", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(reverse("dashboard:chatbot_settings"))
        self.assertEqual(response.status_code, 200)
        response = self.client.post(
            reverse("dashboard:chatbot_settings"),
            {
                "model_name": "gemini-2.0-flash",
                "system_prompt": "You are the HOCET helper.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            ChatbotSettings.load().system_prompt, "You are the HOCET helper."
        )


class TimezoneGreetingTests(TestCase):
    def _post(self, message, **extra):
        payload = {"message": message}
        payload.update(extra)
        return self.client.post(
            "/chatwidget/api/",
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_prompt_uses_user_local_time_for_greeting(self):
        with patch("chatwidget.gemini_utils.datetime") as mock_datetime:
            mock_datetime.now.return_value = real_datetime(
                2026, 1, 1, 15, 30, tzinfo=ZoneInfo("UTC")
            )
            prompt = build_prompt("HOCET", "ctx", "en", user_timezone="UTC")
        self.assertIn("15:30", prompt)
        self.assertIn("(UTC)", prompt)
        self.assertIn(
            "Use the correct greeting based on the user's local time: Good afternoon.",
            prompt,
        )

    def test_prompt_uses_swahili_evening_greeting(self):
        with patch("chatwidget.gemini_utils.datetime") as mock_datetime:
            mock_datetime.now.return_value = real_datetime(
                2026, 1, 1, 20, 0, tzinfo=ZoneInfo("Africa/Dar_es_Salaam")
            )
            prompt = build_prompt("HOCET", "", "sw")
        self.assertIn("Habari za jioni", prompt)

    def test_invalid_timezone_falls_back_to_dar_es_salaam(self):
        prompt = build_prompt("HOCET", "", "en", user_timezone="Not/AZone")
        self.assertIn("Africa/Dar_es_Salaam", prompt)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("chatwidget.views.get_gemini_response", return_value="Hello!")
    def test_timezone_is_forwarded_to_gemini(self, mock_gemini):
        self._post("Hello HOCET, how are you today?", timezone="Asia/Tokyo")
        self.assertEqual(
            mock_gemini.call_args.kwargs["user_timezone"], "Asia/Tokyo"
        )

    def test_chat_js_sends_the_browser_timezone(self):
        script = (
            Path(settings.BASE_DIR)
            / "chatwidget"
            / "static"
            / "chatwidget"
            / "chat.js"
        ).read_text(encoding="utf-8")
        self.assertIn("resolvedOptions().timeZone", script)
        self.assertIn("timezone: userTimezone", script)
