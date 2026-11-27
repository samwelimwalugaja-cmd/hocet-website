from django.conf import settings
from django.db.models import F

from rapidfuzz import fuzz, process

from apps.core.models import FAQ

from .text_utils import normalize_text


def _combined_score(query, choice, **kwargs):
    return max(
        fuzz.ratio(query, choice),
        fuzz.token_sort_ratio(query, choice),
    )


def get_match_threshold():
    return float(getattr(settings, "CHATWIDGET_MATCH_THRESHOLD", 80))


def find_best_match(message, language=None):
    """Return ``(faq, score)`` for the closest FAQ at or above the threshold."""
    queryset = FAQ.objects.filter(is_active=True, is_deleted=False)
    if language in dict(FAQ.Language.choices):
        queryset = queryset.filter(language=language)

    rows = list(queryset)
    if not rows:
        return None, 0.0

    normalized = normalize_text(message)
    if not normalized:
        return None, 0.0

    by_id = {faq.pk: faq for faq in rows}
    choices = {faq.pk: normalize_text(faq.question) for faq in rows}

    result = process.extractOne(
        normalized,
        choices,
        scorer=_combined_score,
        score_cutoff=get_match_threshold(),
    )
    if not result:
        return None, 0.0

    _matched_text, score, faq_id = result
    return by_id.get(faq_id), float(score)


def record_hit(faq):
    if faq is not None:
        FAQ.objects.filter(pk=faq.pk).update(hit_count=F("hit_count") + 1)


def remember_answer(question, answer, language):
    """Store a new OpenAI answer locally so the next visitor is served for free."""
    faq, _created = FAQ.objects.update_or_create(
        question=str(question).strip()[:500],
        language=language if language in dict(FAQ.Language.choices) else FAQ.Language.ENGLISH,
        defaults={
            "answer": str(answer).strip(),
            "source": FAQ.Source.OPENAI,
            "is_active": True,
        },
    )
    return faq
