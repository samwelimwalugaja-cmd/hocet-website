import logging
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings

logger = logging.getLogger(__name__)

DEFAULT_TIMEZONE = "Africa/Dar_es_Salaam"


class GeminiServiceError(Exception):
    pass


def is_configured():
    return bool(getattr(settings, "GEMINI_API_KEY", ""))


def local_time_context(user_timezone, language):
    """Return (timezone name, local time, greeting) for the visitor."""
    timezone_name = str(user_timezone or "").strip() or DEFAULT_TIMEZONE
    try:
        tz = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError, TypeError):
        timezone_name = DEFAULT_TIMEZONE
        tz = ZoneInfo(timezone_name)

    now = datetime.now(tz)
    hour = now.hour
    if hour < 12:
        greeting = "Habari za asubuhi" if language == "sw" else "Good morning"
    elif hour < 18:
        greeting = "Habari za mchana" if language == "sw" else "Good afternoon"
    else:
        greeting = "Habari za jioni" if language == "sw" else "Good evening"
    return timezone_name, now, greeting


def build_prompt(system_prompt, context, language, user_timezone=DEFAULT_TIMEZONE):
    language_name = "Kiswahili" if language == "sw" else "English"
    timezone_name, now, greeting = local_time_context(user_timezone, language)
    return "\n\n".join(
        [
            (system_prompt or "").strip(),
            f"Reply ONLY in {language_name}.",
            "Answer the question using ONLY the HOCET information in the CONTEXT below.",
            "If the answer is not in the CONTEXT, say you do not have that information "
            "and suggest contacting info@hocet.or.tz.",
            "Never invent dates, names, amounts, phone numbers or addresses.",
            f"The user's local time is {now:%H:%M} ({timezone_name}).",
            f"Use the correct greeting based on the user's local time: {greeting}.",
            "If the user says 'habari' or 'hello', reply with the correct greeting "
            "based on their local time.",
            f"Do not say 'Good morning' if it is afternoon or evening in the user's "
            f"timezone ({timezone_name}).",
            "CONTEXT:",
            context or "(no extra context)",
        ]
    )


def get_gemini_response(
    user_message,
    history=None,
    system_prompt="",
    context="",
    language="en",
    model_name=None,
    user_timezone=DEFAULT_TIMEZONE,
):
    if not is_configured():
        raise GeminiServiceError("not_configured")

    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise GeminiServiceError("not_installed") from exc

    prompt = build_prompt(
        system_prompt, context, language, user_timezone=user_timezone
    )

    contents = []
    for turn in history or []:
        if not isinstance(turn, dict):
            continue
        content = str(turn.get("content", "") or "").strip()
        if not content:
            continue
        role = "user" if turn.get("role") == "user" else "model"
        contents.append({"role": role, "parts": [content[:2000]]})
    while contents and contents[0]["role"] == "model":
        contents.pop(0)
    contents.append({"role": "user", "parts": [user_message]})

    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name or getattr(settings, "GEMINI_MODEL", "gemini-2.0-flash"),
            system_instruction=prompt,
        )
        response = model.generate_content(contents)
    except Exception as exc:
        logger.error("Gemini request failed: %s", exc)
        raise GeminiServiceError("api_error") from exc

    text = (getattr(response, "text", "") or "").strip()
    if not text:
        raise GeminiServiceError("empty_response")
    return text
