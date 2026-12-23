import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-dev-fallback")
DEBUG = False
ALLOWED_HOSTS = [
    "167.86.110.54",
    "localhost",
    "127.0.0.1",
    "hocet.or.tz",
    "www.hocet.or.tz",
]
CSRF_TRUSTED_ORIGINS = [
    "http://167.86.110.54:8000",
    "https://hocet.or.tz",
    "https://www.hocet.or.tz",
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "whitenoise.runserver_nostatic",
    "corsheaders",
    "csp",
    "axes",
    "django_recaptcha",
    "tinymce",
    "chatwidget",
    "apps.core",
    "apps.school",
    "apps.projects",
    "apps.children",
    "apps.news",
    "apps.shop",
    "apps.team",
    "apps.dashboard",
    "apps.pagebuilder",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.dashboard.middleware.VisitTrackingMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "csp.middleware.CSPMiddleware",
    "axes.middleware.AxesMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "csp.context_processors.nonce",
                "apps.core.context_processors.navigation",
                "apps.core.context_processors.ui_labels",
                "apps.core.context_processors.site_settings",
                "apps.core.context_processors.donation_payments",
                "apps.core.context_processors.news_highlights",
                "apps.core.context_processors.social_links",
                "apps.core.context_processors.homepage_content",
                "apps.core.context_processors.dynamic_navigation",
                "apps.core.context_processors.navbar_menus",
                "apps.core.context_processors.site_copy",
                "apps.dashboard.context_processors.dashboard_context",
                "apps.pagebuilder.context_processors.builder_styles",
                "apps.pagebuilder.context_processors.builder_edit_mode",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

AUTH_USER_MODEL = "core.User"

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", "English"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Africa/Dar_es_Salaam"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/dashboard/login/"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/"

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "SAMEORIGIN"
SESSION_COOKIE_HTTPONLY = True

AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 1
AXES_LOCKOUT_PARAMETERS = [["username"], ["ip_address"]]
AXES_RESET_ON_SUCCESS = True
AXES_ENABLE_ACCESS_FAILURE_LOG = True
AXES_ENABLE_RETRY_AFTER_HEADER = True

RECAPTCHA_PUBLIC_KEY = os.getenv("RECAPTCHA_PUBLIC_KEY", "")
RECAPTCHA_PRIVATE_KEY = os.getenv("RECAPTCHA_PRIVATE_KEY", "")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

AZAMPAY_ENVIRONMENT = os.getenv("AZAMPAY_ENVIRONMENT", "sandbox").lower()
AZAMPAY_APP_NAME = os.getenv("AZAMPAY_APP_NAME", "")
AZAMPAY_CLIENT_ID = os.getenv("AZAMPAY_CLIENT_ID", "")
AZAMPAY_CLIENT_SECRET = os.getenv("AZAMPAY_CLIENT_SECRET", "")
AZAMPAY_CURRENCY = os.getenv("AZAMPAY_CURRENCY", "TZS")
AZAMPAY_AUTH_URL = os.getenv(
    "AZAMPAY_AUTH_URL",
    "https://authenticator.azampay.co.tz/App/Auth/Token"
    if AZAMPAY_ENVIRONMENT == "live"
    else "https://sandbox.authenticator.azampay.co.tz/App/Auth/Token",
)
AZAMPAY_CHECKOUT_URL = os.getenv(
    "AZAMPAY_CHECKOUT_URL",
    "https://checkout.azampay.co.tz/azampay/mno/checkout"
    if AZAMPAY_ENVIRONMENT == "live"
    else "https://sandbox.azampay.co.tz/azampay/mno/checkout",
)
AZAMPAY_REQUEST_TIMEOUT = int(os.getenv("AZAMPAY_REQUEST_TIMEOUT", "20"))

SAKURA_SMS_API_KEY = os.getenv("SAKURA_SMS_API_KEY", "")
SAKURA_SMS_SENDER = os.getenv("SAKURA_SMS_SENDER", "HOCET")
SAKURA_SMS_URL = os.getenv("SAKURA_SMS_URL", "https://sakurasms.com/api/v1/messages")
SAKURA_SMS_TEST_MODE = os.getenv("SAKURA_SMS_TEST_MODE", "0").lower() in ("1", "true", "yes")

CRDB_PAYMENT_API_URL = os.getenv("CRDB_PAYMENT_API_URL", "")
CRDB_PAYMENT_API_KEY = os.getenv("CRDB_PAYMENT_API_KEY", "")
CHATWIDGET_KNOWLEDGE_BASE = BASE_DIR / "chatwidget" / "data" / "hocet_info.json"
CHATWIDGET_DEFAULT_LANGUAGE = "en"
CHATWIDGET_MATCH_THRESHOLD = float(os.getenv("CHATWIDGET_MATCH_THRESHOLD", "80"))
CHATWIDGET_CACHE_AI_ANSWERS = os.getenv(
    "CHATWIDGET_CACHE_AI_ANSWERS", "1"
).lower() not in ("0", "false", "no")

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("DJANGO_CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = False

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.getenv("EMAIL_HOST") or "mail.hocet.or.tz"
EMAIL_PORT = int(os.getenv("EMAIL_PORT") or 587)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER") or "info@hocet.or.tz"
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL") or "HOCET Website <info@hocet.or.tz>"
CONTACT_EMAIL = os.getenv("CONTACT_EMAIL") or "info@hocet.or.tz"
SERVER_EMAIL = DEFAULT_FROM_EMAIL
EMAIL_TIMEOUT = 10

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "hocet-local",
    }
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "chat": {
            "format": "{levelname} {asctime} {name} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
        "chat_file": {
            "class": "logging.FileHandler",
            "filename": BASE_DIR / "logs" / "chatwidget.log",
            "formatter": "chat",
            "encoding": "utf-8",
        },
        "chatbot_errors_file": {
            "class": "logging.FileHandler",
            "filename": BASE_DIR / "logs" / "chatbot_errors.log",
            "formatter": "verbose",
            "encoding": "utf-8",
            "delay": True,
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "chatwidget": {
            "handlers": ["console", "chat_file", "chatbot_errors_file"],
            "level": "ERROR",
            "propagate": False,
        },
        "chatbot_errors": {
            "handlers": ["chatbot_errors_file"],
            "level": "ERROR",
            "propagate": False,
        },
        "django.security": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
        "axes": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}
