import os

from .base import *  # noqa: F401, F403

DEBUG = True

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-local-development-only")

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", "testserver"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

INTERNAL_IPS = ["127.0.0.1"]
WHITENOISE_USE_FINDERS = True

SILENCED_SYSTEM_CHECKS = ["django_recaptcha.recaptcha_test_key_error"]
