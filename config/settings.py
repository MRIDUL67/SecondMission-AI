
"""
Django settings for config project.
SecondMission AI
"""

import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# =========================================================
# BASE CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local environment variables
load_dotenv(BASE_DIR / ".env")

# =========================================================
# ENVIRONMENT DETECTION
# =========================================================

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

# =========================================================
# HOSTNAME NORMALIZATION
# =========================================================

def _normalize_host(value: str) -> str:
    """Normalize a hostname or URL for Django ALLOWED_HOSTS."""

    cleaned = str(value).strip().strip('"').strip("'")

    for prefix in ("https://", "http://"):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):]

    cleaned = cleaned.split("/")[0].strip().rstrip(".")

    if not cleaned or "\\" in cleaned or ":" in cleaned:
        return ""

    return cleaned.lower()


# =========================================================
# SECRET KEY
# =========================================================

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY") or os.getenv("SECRET_KEY")

if not SECRET_KEY:
    if IS_VERCEL:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY or SECRET_KEY must be configured on Vercel."
        )
    SECRET_KEY = (
        "django-insecure-8h9%mt0b+tz%8kd=pi4a*uh!+swaq*_"
        "*$rot5cy7iso$_n*d$c"
    )

# =========================================================
# DEBUG CONFIGURATION
# =========================================================

DEBUG = (
    not IS_VERCEL
    and os.getenv("DJANGO_DEBUG", "False").lower() in ("true", "1", "yes")
)

# =========================================================
# ALLOWED HOSTS
# =========================================================

_local_hosts = [
    "127.0.0.1",
    "localhost",
]

_static_production_hosts = [
    "second-mission-ai.vercel.app",
]

_vercel_env_hosts = [
    _normalize_host(os.getenv(var, ""))
    for var in (
        "VERCEL_URL",
        "VERCEL_BRANCH_URL",
        "VERCEL_PROJECT_PRODUCTION_URL",
    )
    if os.getenv(var, "").strip()
]

_extra_env_hosts = [
    _normalize_host(host)
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",")
    if host.strip() and host.strip() != "*"
]

ALLOWED_HOSTS = list(
    dict.fromkeys(
        host
        for host in [
            *_static_production_hosts,
            *_vercel_env_hosts,
            *_extra_env_hosts,
            *_local_hosts,
        ]
        if host and host != "*"
    )
)

# =========================================================
# CSRF CONFIGURATION
# =========================================================

_https_hosts = [
    host for host in ALLOWED_HOSTS
    if host not in _local_hosts
]

_extra_csrf_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "DJANGO_CSRF_TRUSTED_ORIGINS", ""
    ).split(",")
    if origin.strip()
]

CSRF_TRUSTED_ORIGINS = list(
    dict.fromkeys(
        [
            *(f"https://{host}" for host in _https_hosts),
            *_extra_csrf_origins,
        ]
    )
)

# =========================================================
# SECURITY SETTINGS
# =========================================================

if IS_VERCEL or not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

if IS_VERCEL:
    SECURE_SSL_REDIRECT = True

X_FRAME_OPTIONS = "DENY"

# Validate hostnames
_bad_hosts = [
    host for host in ALLOWED_HOSTS
    if "\\" in host or host == "*"
]

if _bad_hosts:
    raise ImproperlyConfigured(
        f"Invalid ALLOWED_HOSTS entries: {_bad_hosts}"
    )

# Safe diagnostic output: hostname information only
print(f"[SecondMission] IS_VERCEL = {IS_VERCEL}")
print(f"[SecondMission] DEBUG = {DEBUG}")
print(f"[SecondMission] ALLOWED_HOSTS = {ALLOWED_HOSTS}")
print(f"[SecondMission] CSRF_TRUSTED_ORIGINS = {CSRF_TRUSTED_ORIGINS}")

# =========================================================
# APPLICATIONS
# =========================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "translator",
]

# =========================================================
# MIDDLEWARE
# =========================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# =========================================================
# URL CONFIGURATION
# =========================================================

ROOT_URLCONF = "config.urls"

# =========================================================
# TEMPLATES
# =========================================================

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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# =========================================================
# DATABASE
# =========================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# =========================================================
# PASSWORD VALIDATION
# =========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# =========================================================
# INTERNATIONALIZATION
# =========================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True
USE_TZ = True

# =========================================================
# STATIC FILES
# =========================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# =========================================================
# GEMINI API
# =========================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash",
)

# =========================================================
# EMAIL
# =========================================================

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}
