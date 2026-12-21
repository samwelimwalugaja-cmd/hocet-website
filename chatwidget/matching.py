from django.conf import settings
from django.db.models import F

from rapidfuzz import fuzz, process

from apps.core.models import FAQ

from .text_utils import normalize_text


def _combined_score(query, choice, **kwargs):
    return max(
        fuzz.ratio(query, choice),
        fuzz.token_sort_ratio(query, choice),
        fuzz.token_set_ratio(query, choice),
    )


def get_match_threshold():
    return float(getattr(settings, "CHATWIDGET_MATCH_THRESHOLD", 80))


def _best_match(rows, normalized, threshold):
    choices = {
        faq.pk: normalize_text(faq.question)
        for faq in rows
        if normalize_text(faq.question)
    }
    if not choices:
        return None, 0.0

    by_id = {faq.pk: faq for faq in rows}
    result = process.extractOne(
        normalized,
        choices,
        scorer=_combined_score,
        score_cutoff=threshold,
    )
    if not result:
        return None, 0.0

    _matched_text, score, faq_id = result
    return by_id.get(faq_id), float(score)


def find_best_match(message, language=None):
    """Return ``(faq, score)`` for the closest FAQ at or above the threshold.

    Every FAQ in the database is searchable. A FAQ written in the visitor's
    language is preferred, but a match in the other language is used when no
    same-language question is close enough.
    """
    normalized = normalize_text(message)
    if not normalized:
        return None, 0.0

    threshold = get_match_threshold()
    rows = list(FAQ.objects.filter(is_deleted=False))
    if not rows:
        return None, 0.0

    if language in dict(FAQ.Language.choices):
        same_language = [faq for faq in rows if faq.language == language]
        faq, score = _best_match(same_language, normalized, threshold)
        if faq is not None:
            return faq, score

    return _best_match(rows, normalized, threshold)


def score_question(faq, message):
    """Score one FAQ against a message without applying the threshold."""
    normalized = normalize_text(message)
    if not normalized or faq is None:
        return 0.0
    return float(_combined_score(normalized, normalize_text(faq.question)))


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
