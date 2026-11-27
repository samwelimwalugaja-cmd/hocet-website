import hashlib
import json
import logging
import sys
import urllib.parse
import urllib.request

from django.conf import settings
from django.core.cache import cache
from openai import OpenAI

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a professional Swahili-to-English translator for HOCET "
    "(Hananasif Orphanage Centre), a children's charity in Tanzania. "
    "Translate the user's text into natural, accurate English. "
    "Keep names, numbers, currency and line breaks exactly as they are. "
    "Return only the translation, with no explanation or quotation marks."
)


def _translate_mymemory(text):
    query = urllib.parse.urlencode({"q": text, "langpair": "sw|en"})
    url = "https://api.mymemory.translated.net/get?" + query
    request = urllib.request.Request(url, headers={"User-Agent": "HOCET/1.0"})
    with urllib.request.urlopen(request, timeout=10) as response:
        data = json.load(response)
    if data.get("responseStatus") != 200:
        raise ValueError(str(data.get("responseDetails", "translation failed")))
    translated = (data.get("responseData") or {}).get("translatedText", "")
    if not translated or translated.startswith("MYMEMORY WARNING"):
        raise ValueError("translation service returned no result")
    return translated.strip()


def _translate_openai(text):
    api_key = getattr(settings, "OPENAI_API_KEY", None)
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured")
    response = OpenAI(api_key=api_key).chat.completions.create(
        model=getattr(settings, "OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        temperature=0,
        max_tokens=max(200, min(4000, len(text) * 3)),
    )
    return (response.choices[0].message.content or "").strip()


def translate_to_english(text):
    """Translate Swahili text to English, falling back to the original text.

    Staff write one language only. Translations are generated on save and
    cached so the same text is never translated twice.
    """
    text = (text or "").strip()
    if not text or "test" in sys.argv:
        return text

    cache_key = "sw-en:" + hashlib.sha256(text.encode("utf-8")).hexdigest()
    cached = cache.get(cache_key)
    if cached:
        return cached

    for provider in (_translate_mymemory, _translate_openai):
        try:
            translated = provider(text)
        except Exception:
            logger.exception("%s failed", provider.__name__)
            continue
        if translated:
            cache.set(cache_key, translated, 60 * 60 * 24 * 30)
            return translated

    logger.warning("Could not translate text: %s", text[:120])
    return text


SUMMARIZE_PROMPT = (
    "You are a professional editor for HOCET, a children's charity in "
    "Tanzania. Rewrite the user's text to be concise, engaging and clear. "
    "Keep the original meaning and all names, numbers and key facts. "
    "For a title, produce one short powerful headline. For a paragraph, "
    "produce at most three short sentences. Return only the rewritten text."
)


def _summarize_openai(text, field_label=""):
    api_key = getattr(settings, "OPENAI_API_KEY", None)
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured")
    instruction = SUMMARIZE_PROMPT
    if field_label:
        instruction += f" The field is: {field_label}."
    response = OpenAI(api_key=api_key, max_retries=1).chat.completions.create(
        model=getattr(settings, "OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": instruction},
            {"role": "user", "content": text},
        ],
        temperature=0.4,
        max_tokens=300,
    )
    return (response.choices[0].message.content or "").strip()


def _summarize_locally(text, field_label=""):
    """Deterministic, offline fallback used when OpenAI is unavailable."""
    text = " ".join((text or "").split())
    if not text:
        return ""
    lowered = (field_label or "").lower()
    is_title = any(word in lowered for word in ("title", "heading", "name"))
    words = text.split()
    limit = 14 if is_title else 45
    if len(words) <= limit:
        return text
    shortened = " ".join(words[:limit]).rstrip(",;:- ")
    if is_title:
        return shortened
    sentences = [part.strip() for part in shortened.split(".") if part.strip()]
    if sentences:
        shortened = ". ".join(sentences)
    return f"{shortened}..."


def summarize_for_field(text, field_label=""):
    """Shorten staff text for a form field, with an offline fallback."""
    text = (text or "").strip()
    if not text:
        return ""
    if "test" not in sys.argv:
        try:
            result = _summarize_openai(text, field_label)
            if result:
                return result
        except Exception as error:
            logger.warning("AI summarization failed (%s); using local fallback", error)
    return _summarize_locally(text, field_label)
