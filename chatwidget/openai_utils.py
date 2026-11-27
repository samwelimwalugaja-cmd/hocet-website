import json
import logging
from pathlib import Path

from django.conf import settings
from openai import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    RateLimitError,
    OpenAI,
)

from .text_utils import tokenize

logger = logging.getLogger(__name__)

_client = None

DECLINE_EN = (
    "Sorry, I am the HOCET AI Assistant. I can only answer questions related to "
    "HOCET, our school, projects, and how to donate. How can I help you with HOCET?"
)

DECLINE_SW = (
    "Samahani, mimi ni Msaidizi wa AI wa HOCET. Ninaweza kujibu maswali yanayohusu "
    "HOCET, shule yetu, miradi na namna ya kuchangia tu. Ninawezaje kukusaidia kuhusu HOCET?"
)

FALLBACK_EN = (
    "Sorry, I do not have that information. Please contact info@hocet.or.tz "
    "or visit the Donate page."
)

FALLBACK_SW = (
    "Samahani, sina taarifa hizo. Tafadhali wasiliana na info@hocet.or.tz "
    "au tembelea ukurasa wa Donate."
)

CACHE_EXCLUDED_REPLIES = frozenset(
    {DECLINE_EN, DECLINE_SW, FALLBACK_EN, FALLBACK_SW}
)

SWAHILI_MARKERS = frozenset(
    {
        "ni", "nini", "kwanini", "gani", "gan", "wapi", "lini", "nani", "kwa",
        "ya", "za", "la", "wa", "kitu", "ktu", "hii", "hiyo", "hayo", "hili",
        "pia", "sana", "asante", "karibu", "taasisi", "shule", "wanafunzi",
        "mradi", "miradi", "malipo", "kudhamini", "dhamini", "mtoto", "watoto",
        "yatima", "historia", "miaka", "mwaka", "ilianzishwa", "lilianzishwa",
        "kuanzishwa", "kuhusu", "eleza", "elezea", "tafadhali", "samahani",
        "habari", "nataka", "nifundishe", "kutengeneza", "kuna", "ipo", "lipo",
        "je", "kwani", "hapa", "wao", "yeye", "mimi", "wewe", "tunataka",
        "nimeuliza", "swali", "jibu", "fedha", "pesa", "gharama", "bei", "bure",
    }
)

ENGLISH_MARKERS = frozenset(
    {
        "what", "wat", "wot", "wht", "who", "whom", "whose", "when", "where",
        "why", "how", "is", "are", "was", "were", "do", "does", "did", "can",
        "could", "will", "would", "should", "the", "a", "an", "of", "to", "for",
        "in", "on", "at", "by", "with", "from", "about", "tell", "me", "you",
        "your", "i", "my", "we", "our", "they", "please", "thanks", "thank",
        "hello", "hi", "founded", "founding", "school", "history", "mission",
        "vision", "values", "projects", "project", "donate", "donation",
        "payment", "payments", "sponsor", "sponsorship", "children", "child",
        "contact", "email", "address", "much", "many", "cost", "year", "years",
        "student", "students", "free", "admission", "admissions", "explain",
        "information",
    }
)


class ChatServiceError(Exception):
    pass


def detect_language(text):
    """Detect Swahili vs English from marker words, defaulting to configured language."""
    words = tokenize(text)
    swahili_hits = sum(1 for word in words if word in SWAHILI_MARKERS)
    english_hits = sum(1 for word in words if word in ENGLISH_MARKERS)
    if swahili_hits > english_hits:
        return "sw"
    if english_hits > swahili_hits:
        return "en"
    return getattr(settings, "CHATWIDGET_DEFAULT_LANGUAGE", "en") or "en"


def is_cacheable_reply(reply):
    """Declines and fallbacks must not be learned as FAQ answers."""
    text = str(reply or "").strip()
    if not text:
        return False
    return text not in CACHE_EXCLUDED_REPLIES


def _get_client():
    global _client
    api_key = getattr(settings, "OPENAI_API_KEY", None)
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured")
    if _client is None:
        _client = OpenAI(api_key=api_key)
    return _client


def load_knowledge_base():
    path = Path(
        getattr(
            settings,
            "CHATWIDGET_KNOWLEDGE_BASE",
            Path(settings.BASE_DIR) / "chatwidget" / "data" / "hocet_info.json",
        )
    )
    if not path.exists():
        logger.warning("Chat knowledge base not found: %s", path)
        return []

    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        logger.warning("Could not read chat knowledge base: %s", exc)
        return []

    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return []

    blocks = []
    for item in data:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        english = str(item.get("content_en", "") or "").strip()

        if not english:
            legacy = str(item.get("content", "") or "").strip()
            if "In English:" in legacy:
                english = legacy.split("In English:", 1)[1].strip()
            else:
                english = legacy

        if english:
            blocks.append({"title": title, "content_en": english})
    return blocks


def build_context(blocks):
    lines = []
    for block in blocks:
        title = block.get("title", "")
        if block.get("content_en"):
            lines.append(f"[{title}] ENGLISH: {block['content_en']}")
    return "\n".join(lines)


def build_system_prompt(language, context):
    if language == "sw":
        language_rule = (
            "Ujumbe wa mwisho wa mtumiaji uko katika Kiswahili. Jibu KWA KISWAHILI TU. "
            f"Kama swali halihusiani na HOCET, jibu KWA MAANDISHI HAYA HALISI: {DECLINE_SW}"
        )
        fallback_rule = f"Kama jibu halipatikani katika CONTEXT, jibu KWA MAANDISHI HAYA HALISI: {FALLBACK_SW}"
    else:
        language_rule = (
            "The visitor's LAST message is in English. Reply ONLY in English. "
            f"If the question is unrelated to HOCET, reply with EXACTLY this text: {DECLINE_EN}"
        )
        fallback_rule = f"If the answer is not in the CONTEXT, reply with EXACTLY this text: {FALLBACK_EN}"

    return (
        "You are HOCET AI Assistant, the official assistant of HOCET "
        "(Hananasif Orphanage Centre) in Tanzania.\n"
        "STRICT RULES:\n"
        "1. Answer ONLY from the HOCET information in the CONTEXT below. Do not use "
        "outside knowledge. Never invent dates, names, amounts or contacts.\n"
        "2. Keep HOCET Head Office (the parent organisation, founded in 2002) and "
        "HOCET Secondary School / HSS (the school, co-founded in 2007 with Kujali "
        "International) clearly separate. Never mix their facts.\n"
        "3. Keep answers short, warm and helpful. Talk only about HOCET's history, "
        "mission and values, the school, its projects, donations, sponsorship and "
        "contact details.\n"
        f"4. {language_rule}\n"
        f"5. {fallback_rule}\n"
        "6. If the visitor changes language mid-conversation, follow the language of "
        "the LAST message only.\n\n"
        f"CONTEXT:\n{context}"
    )


def _log_api_error(label, exc):
    logger.error(
        "%s | status=%s | code=%s | request_id=%s | message=%s",
        label,
        getattr(exc, "status_code", None),
        getattr(exc, "code", None),
        getattr(exc, "request_id", None),
        exc,
    )


def get_openai_response(user_message, history=None, language=None):
    language = language or detect_language(user_message)
    context = build_context(load_knowledge_base())
    system_prompt = build_system_prompt(language, context)

    messages = [{"role": "system", "content": system_prompt}]
    for turn in history or []:
        if not isinstance(turn, dict):
            continue
        role = turn.get("role")
        content = str(turn.get("content", "") or "").strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content[:1000]})
    messages.append({"role": "user", "content": user_message})

    try:
        response = _get_client().chat.completions.create(
            model=getattr(settings, "OPENAI_MODEL", "gpt-4o-mini"),
            messages=messages,
            temperature=0.2,
            max_tokens=400,
        )
        return response.choices[0].message.content.strip()
    except AuthenticationError as exc:
        _log_api_error("OpenAI 401 Unauthorized - API key is invalid, revoked or missing", exc)
        raise ChatServiceError("authentication_failed") from exc
    except RateLimitError as exc:
        _log_api_error("OpenAI 429 Quota exceeded or rate limit reached", exc)
        raise ChatServiceError("rate_limited") from exc
    except APIConnectionError as exc:
        _log_api_error("OpenAI connection error - could not reach the API", exc)
        raise ChatServiceError("connection_failed") from exc
    except APIError as exc:
        _log_api_error("OpenAI API error", exc)
        raise ChatServiceError("api_error") from exc
    except ValueError as exc:
        logger.error("Chat configuration error: %s", exc)
        raise ChatServiceError("configuration_error") from exc
