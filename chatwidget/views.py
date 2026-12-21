import json
import logging

from django.conf import settings
from django.http import JsonResponse
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from openai import APIConnectionError, APIError, AuthenticationError, RateLimitError

from apps.core.models import ChatbotQuestion, ChatbotSettings, FAQ

from .gemini_utils import (
    GeminiServiceError,
    get_gemini_response,
    is_configured as gemini_is_configured,
)
from .matching import find_best_match, record_hit, remember_answer, score_question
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

SESSION_HISTORY_KEY = "hocet_chat_history"
MAX_HISTORY_TURNS = 10


def _session_history(request):
    history = request.session.get(SESSION_HISTORY_KEY, [])
    if not isinstance(history, list):
        return []
    clean = []
    for turn in history[-MAX_HISTORY_TURNS:]:
        if not isinstance(turn, dict):
            continue
        role = turn.get("role")
        content = str(turn.get("content", "") or "").strip()
        if role in {"user", "assistant"} and content:
            clean.append({"role": role, "content": content[:1000]})
    return clean


def _remember_turn(request, question, answer):
    history = _session_history(request)
    history.append({"role": "user", "content": question[:1000]})
    history.append({"role": "assistant", "content": answer[:1000]})
    request.session[SESSION_HISTORY_KEY] = history[-MAX_HISTORY_TURNS:]


def _previous_question(history):
    for turn in reversed(history):
        if turn["role"] == "user" and turn["content"].strip():
            return turn["content"]
    return ""


def _faq_context(limit=200, max_chars=14000):
    """All useful FAQ knowledge, trimmed so the Gemini prompt stays small."""
    blocks = []
    total = 0
    for faq in FAQ.objects.exclude(answer="").order_by("-hit_count", "question")[:limit]:
        block = f"Q: {faq.question}\nA: {faq.answer}"
        if total + len(block) > max_chars:
            break
        blocks.append(block)
        total += len(block) + 2
    return "\n\n".join(blocks)


def _log_question(question, answer, language, source):
    try:
        ChatbotQuestion.objects.create(
            question=question[:500],
            answer=answer,
            language=language,
            source=source,
        )
    except Exception:
        logger.exception("Could not save the chatbot question log")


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

        user_timezone = str(payload.get("timezone", "") or "").strip()[:64]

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

        memory = _session_history(request)
        history = memory or clean_history

        faq, score = find_best_match(message, language=language)
        if faq is None and memory:
            previous = _previous_question(memory)
            if previous:
                candidate, candidate_score = find_best_match(
                    f"{previous} {message}", language=language
                )
                previous_match, _previous_score = find_best_match(
                    previous, language=language
                )
                if (
                    candidate is not None
                    and (
                        previous_match is None
                        or candidate.pk != previous_match.pk
                    )
                    and score_question(candidate, message) >= 35
                ):
                    faq, score = candidate, candidate_score
        if faq is not None:
            record_hit(faq)
            _remember_turn(request, message, faq.answer)
            _log_question(message, faq.answer, language, "knowledge_base")
            return JsonResponse(
                {
                    "reply": faq.answer,
                    "language": language,
                    "source": "knowledge_base",
                    "score": round(score, 1),
                }
            )

        source = ""
        try:
            if gemini_is_configured():
                chatbot_settings = ChatbotSettings.load()
                reply = get_gemini_response(
                    message,
                    history=history,
                    system_prompt=chatbot_settings.effective_system_prompt,
                    context=_faq_context(),
                    language=language,
                    model_name=chatbot_settings.model_name or None,
                    user_timezone=user_timezone,
                )
                source = "gemini"
            else:
                reply = get_openai_response(
                    message, history=history, language=language
                )
                source = "openai"
        except GeminiServiceError as exc:
            error_logger.error(
                "Gemini request failed | reason=%s | language=%s | message=%s | cause=%s",
                exc,
                language,
                message[:300],
                exc.__cause__,
            )
            try:
                reply = get_openai_response(
                    message, history=history, language=language
                )
                source = "openai"
            except ChatServiceError as openai_exc:
                error_logger.error(
                    "OpenAI fallback failed | reason=%s | language=%s | message=%s",
                    openai_exc,
                    language,
                    message[:300],
                )
                return _service_unavailable(language)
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
                logger.exception("Could not save the AI answer to the FAQ table")

        _remember_turn(request, message, reply)
        _log_question(message, reply, language, source)
        return JsonResponse(
            {"reply": reply, "language": language, "source": source}
        )
