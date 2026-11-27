import logging
import sys

from django.conf import settings
from django.core.cache import cache
from openai import OpenAI

logger = logging.getLogger(__name__)


ICON_CHOICES = [
    ("", "No icon"),
    ("arrow-right", "Arrow right"),
    ("heart", "Heart"),
    ("hands", "Helping hands"),
    ("graduation", "Graduation"),
    ("book", "Book"),
    ("users", "People"),
    ("health", "Health"),
    ("leaf", "Leaf"),
    ("home", "Home"),
    ("target", "Target"),
    ("trophy", "Trophy"),
    ("shield", "Shield"),
    ("palette", "Arts and creativity"),
    ("download", "Download"),
    ("image", "Gallery"),
    ("briefcase", "Work and projects"),
    ("calendar", "Calendar"),
    ("location", "Location"),
    ("phone", "Phone"),
    ("mail", "Email"),
    ("lightbulb", "Idea"),
    ("clock", "History"),
    ("chart", "Impact and statistics"),
    ("eye", "View and explore"),
    ("check", "Check"),
    ("lock", "Safety and privacy"),
    ("edit", "Apply and edit"),
    ("search", "Search"),
]

ICON_VALUES = tuple(value for value, _ in ICON_CHOICES if value)
ICON_LABELS = dict(ICON_CHOICES)


ICON_KEYWORDS = (
    (("donat", "give", "giving", "fund", "sponsor", "support", "mchango", "toa", "saidia"), "hands"),
    (("contact", "call", "phone", "whatsapp", "mawasiliano", "simu"), "phone"),
    (("email", "mail", "message", "barua", "ujumbe"), "mail"),
    (("learn", "education", "school", "study", "academic", "elimu", "shule", "masomo"), "graduation"),
    (("read", "more", "view", "explore", "details", "soma", "angalia", "zaidi"), "eye"),
    (("download", "report", "pdf", "pakua", "ripoti"), "download"),
    (("gallery", "photo", "image", "picture", "picha"), "image"),
    (("health", "nutrition", "medical", "doctor", "afya", "lishe"), "health"),
    (("volunteer", "apply", "register", "join", "jiunge", "omba"), "edit"),
    (("child", "sponsor", "adopt", "mtoto", "udhamini", "care"), "heart"),
    (("work", "project", "program", "career", "kazi", "mradi"), "briefcase"),
    (("event", "calendar", "schedule", "tarehe", "sherehe"), "calendar"),
    (("location", "visit", "address", "mahali", "tembelea"), "location"),
    (("protect", "safe", "security", "policy", "usalama", "sheria"), "shield"),
    (("art", "creative", "culture", "sanaa", "utamaduni"), "palette"),
    (("nature", "environment", "farm", "green", "mazingira", "kilimo"), "leaf"),
    (("success", "award", "win", "achievement", "tuzo", "ushindi"), "trophy"),
    (("goal", "mission", "target", "future", "lengo", "malengo"), "target"),
    (("impact", "stats", "statistics", "takwimu"), "chart"),
    (("history", "story", "about", "hadithi", "historia"), "clock"),
    (("idea", "innovation", "skill", "training", "wazo", "ujuzi"), "lightbulb"),
    (("search", "find", "tafuta"), "search"),
    (("home", "back", "nyumbani", "rudi"), "home"),
    (("book", "library", "reading", "vitabu"), "book"),
    (("team", "people", "staff", "community", "watu", "jamii"), "users"),
    (("check", "confirm", "done", "save", "thibitisha", "kamilika"), "check"),
    (("privacy", "secure", "lock", "faragha"), "lock"),
    (("next", "continue", "proceed", "endelea"), "arrow-right"),
)


ICON_PROMPT = (
    "You choose icons for website buttons at HOCET, a children's charity in "
    "Tanzania. Reply with exactly one value from this list and nothing else: "
    + ", ".join(ICON_VALUES)
    + ". Base the choice on the button label first, then the surrounding paragraph."
)


def _openai_icon(label, context):
    api_key = getattr(settings, "OPENAI_API_KEY", None)
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured")
    user = "Button: " + (label or "") + "\nParagraph: " + (context or "")
    response = OpenAI(api_key=api_key, max_retries=1).chat.completions.create(
        model=getattr(settings, "OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": ICON_PROMPT},
            {"role": "user", "content": user},
        ],
        temperature=0,
        max_tokens=20,
    )
    value = (response.choices[0].message.content or "").strip().lower()
    if value not in ICON_VALUES:
        raise ValueError("AI returned an icon outside the allowed list")
    return value


def _local_icon(label, context):
    label_text = " ".join(str(label or "").split()).lower()
    context_text = " ".join(str(context or "").split()).lower()
    best_icon = "arrow-right"
    best_score = 0
    for keywords, icon in ICON_KEYWORDS:
        score = sum(3 for word in keywords if word in label_text)
        score += sum(1 for word in keywords if word in context_text)
        if score > best_score:
            best_score = score
            best_icon = icon
    return best_icon


def suggest_icon(label="", context=""):
    """Pick a fitting icon from the shared list, with an offline fallback."""
    label = str(label or "").strip()
    context = str(context or "").strip()
    if not label and not context:
        return {"icon": "", "label": "", "reason": "Add a button name first."}

    icon = ""
    if "test" not in sys.argv and not cache.get("icon-ai-unavailable"):
        try:
            icon = _openai_icon(label, context)
        except Exception as error:
            cache.set("icon-ai-unavailable", True, 60 * 60)
            logger.warning("AI icon suggestion failed (%s); using local fallback", error)

    if not icon:
        icon = _local_icon(label, context)

    return {
        "icon": icon,
        "label": ICON_LABELS.get(icon, icon),
        "reason": (
            "Chosen from the button name “%s” and its paragraph." % label
            if label
            else "Chosen from the paragraph text."
        ),
    }
