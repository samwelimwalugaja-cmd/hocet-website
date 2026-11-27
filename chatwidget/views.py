import json
import logging

from django.conf import settings
from django.http import JsonResponse
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from openai import APIConnectionError, APIError, AuthenticationError, RateLimitError

from .matching import find_best_match, record_hit, remember_answer
from .openai_utils import (
    ChatServiceError,
    detect_language,
    get_openai_response,
    is_cacheable_reply,
)

logger = logging.getLogger(__name__)
error_logger = logging.getLogger("chatbot_errors")

FRIENDLY_ERROR_SW = (
    "Samahani, msaidizi wetu wa AI anapumzika kwa muda. Tafadhali jaribu tena baadaye, "
    "au wasiliana nasi moja kwa moja kupitia ukurasa wa Contact."
)
FRIENDLY_ERROR_EN = (
    "Sorry, our AI assistant is taking a short break. Please try again later, "
    "or contact us directly through the Contact page."
)
FRIENDLY_ERRORS = {"sw": FRIENDLY_ERROR_SW, "en": FRIENDLY_ERROR_EN}
FRIENDLY_ERROR = FRIENDLY_ERROR_EN

RETRY_LABELS = {"sw": "Jaribu tena", "en": "Try again"}
CONTACT_LABELS = {"sw": "Wasiliana nasi", "en": "Contact us"}


def _service_unavailable(language):
    return JsonResponse(
        {
            "error": FRIENDLY_ERRORS.get(language, FRIENDLY_ERROR_EN),
            "retry_label": RETRY_LABELS.get(language, RETRY_LABELS["en"]),
            "contact_label": CONTACT_LABELS.get(language, CONTACT_LABELS["en"]),
            "contact_url": reverse("core:contact"),
        },
        status=503,
    )


@method_decorator(csrf_exempt, name="dispatch")
class ChatAPIView(View):
    def post(self, request):
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return JsonResponse({"error": "Invalid request."}, status=400)

        message = str(payload.get("message", "")).strip()
        if not message:
            return JsonResponse({"error": "Message is required."}, status=400)
        if len(message) > 1000:
            return JsonResponse({"error": "Message is too long."}, status=400)

        history = payload.get("history", [])
        if not isinstance(history, list):
            history = []
        clean_history = []
        for turn in history[-8:]:
            if not isinstance(turn, dict):
                continue
            role = turn.get("role")
            content = str(turn.get("content", "") or "").strip()
            if role in {"user", "assistant"} and content:
                clean_history.append({"role": role, "content": content[:1000]})

        language = detect_language(message)

        faq, score = find_best_match(message, language=language)
        if faq is not None:
            record_hit(faq)
            return JsonResponse(
                {
                    "reply": faq.answer,
                    "language": language,
                    "source": "knowledge_base",
                    "score": round(score, 1),
                }
            )

        try:
            reply = get_openai_response(
                message, history=clean_history, language=language
            )
        except ChatServiceError as exc:
            error_logger.error(
                "Chat request failed | reason=%s | language=%s | message=%s | cause=%s",
                exc,
                language,
                message[:300],
                exc.__cause__,
            )
            return _service_unavailable(language)
        except (RateLimitError, AuthenticationError, APIConnectionError, APIError) as exc:
            error_logger.error(
                "OpenAI SDK error | type=%s | status=%s | code=%s | language=%s | message=%s",
                type(exc).__name__,
                getattr(exc, "status_code", None),
                getattr(exc, "code", None),
                language,
                exc,
            )
            return _service_unavailable(language)
        except Exception:
            error_logger.exception(
                "Unexpected ChatWidget API error | language=%s | message=%s",
                language,
                message[:300],
            )
            return _service_unavailable(language)

        if getattr(settings, "CHATWIDGET_CACHE_AI_ANSWERS", True) and is_cacheable_reply(reply):
            try:
                remember_answer(message, reply, language)
            except Exception:
                logger.exception("Could not save the OpenAI answer to the FAQ table")

        return JsonResponse(
            {"reply": reply, "language": language, "source": "openai"}
        )
