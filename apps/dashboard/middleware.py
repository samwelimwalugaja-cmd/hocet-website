import ipaddress
import logging
import time
from datetime import timedelta

from django.utils import timezone

from .models import PageVisit

logger = logging.getLogger(__name__)

# How long the same visitor (IP) is ignored before a new visit is recorded.
DEDUPE_WINDOW = 30 * 60

# Prefixes that are never counted as website traffic.
SKIP_PREFIXES = (
    "/dashboard",
    "/admin",
    "/static",
    "/media",
    "/chatwidget",
)

# Anything ending like this is an asset, not a page view.
SKIP_SUFFIXES = (
    ".css",
    ".js",
    ".map",
    ".json",
    ".xml",
    ".txt",
    ".ico",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".webp",
    ".woff",
    ".woff2",
    ".ttf",
    ".pdf",
)

# Search engine and social crawlers. "bot" is not used alone on purpose:
# real devices such as CUBOT phones contain it in their user agent.
BOT_MARKERS = (
    "googlebot",
    "google-inspectiontool",
    "adsbot-google",
    "mediapartners-google",
    "bingbot",
    "slurp",
    "duckduckbot",
    "baiduspider",
    "yandexbot",
    "sogou",
    "exabot",
    "petalbot",
    "semrushbot",
    "ahrefsbot",
    "mj12bot",
    "dotbot",
    "applebot",
    "facebookexternalhit",
    "twitterbot",
    "linkedinbot",
    "pinterestbot",
    "whatsapp",
    "telegrambot",
    "gptbot",
    "chatgpt-user",
    "claudebot",
    "claude-web",
    "perplexitybot",
    "ccbot",
    "bytespider",
    "amazonbot",
    "crawler",
    "spider",
)

SESSION_KEY = "tracked_visits"


def _client_ip(request):
    """Return a validated visitor IP, honouring reverse-proxy headers."""
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    candidate = forwarded.split(",")[0].strip() if forwarded else ""
    if not candidate:
        candidate = request.META.get("REMOTE_ADDR", "")
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None


def _is_bot(user_agent):
    agent = user_agent.lower()
    return any(marker in agent for marker in BOT_MARKERS)


class VisitTrackingMiddleware:
    """Record anonymous page views in :class:`PageVisit`.

    Staff sessions and crawlers are skipped, and the same IP is only
    recorded once every 30 minutes (tracked in the visitor's session).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            self._track(request, response)
        except Exception:  # never break a page because analytics failed
            logger.exception("Could not record page visit")
        return response

    def _track(self, request, response):
        if request.method != "GET" or response.status_code >= 400:
            return

        path = request.path
        if path.startswith(SKIP_PREFIXES) or path.lower().endswith(SKIP_SUFFIXES):
            return

        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated and (user.is_staff or user.is_superuser):
            return

        user_agent = request.META.get("HTTP_USER_AGENT", "")[:1000]
        if _is_bot(user_agent):
            return

        ip_address = _client_ip(request)
        if not ip_address:
            return

        if self._already_tracked(request, ip_address):
            return

        PageVisit.objects.create(
            path=path[:500],
            ip_address=ip_address,
            user_agent=user_agent,
        )

    def _already_tracked(self, request, ip_address):
        now = time.time()
        session = getattr(request, "session", None)

        if session is not None:
            visits = session.get(SESSION_KEY, {})
            last_seen = visits.get(ip_address)
            if last_seen and now - last_seen < DEDUPE_WINDOW:
                return True

        since = timezone.now() - timedelta(seconds=DEDUPE_WINDOW)
        if PageVisit.objects.filter(ip_address=ip_address, visited_at__gte=since).exists():
            recent = True
        else:
            recent = False

        if session is not None:
            visits = {
                ip: seen
                for ip, seen in session.get(SESSION_KEY, {}).items()
                if now - seen < DEDUPE_WINDOW
            }
            visits[ip_address] = now
            session[SESSION_KEY] = visits

        return recent
