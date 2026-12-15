"""Django settings for book2 vue django.

Everything that differs between a laptop and a deployment comes from the environment.
SQLite by default so a fresh clone runs with nothing but `pip install -r
requirements.txt`; point `DATABASE_URL` at the real database when it exists.
"""

import os
import re
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent


def normalize_database_url(raw_url: str) -> str:
    """Strip a SQLAlchemy-style driver suffix from a database URL's scheme.

    The platform's sandboxes and servers may hand over DATABASE_URL in SQLAlchemy's
    form ("postgresql+psycopg://..."); dj-database-url reads only the scheme before
    the "+". An empty or already-plain URL passes through unchanged.
    """
    return re.sub(r"^([a-z]+)\+[a-z0-9_]+://", r"\1://", raw_url)


_DATABASE_URL = normalize_database_url(os.getenv("DATABASE_URL", ""))

# Set DJANGO_SECRET_KEY in every deployment: the fallback is for a laptop only.
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "insecure-development-key-change-me")
DEBUG = os.getenv("DJANGO_DEBUG", "false").lower() == "true"
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "*").split(",") if h.strip()]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
    "app",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

# One database alias, "default": a single web server talking to one PostgreSQL
# database is sufficient for this low-volume, personal-use deployment (NFR-008).
DATABASES = {
    "default": dj_database_url.parse(
        _DATABASE_URL or f"sqlite:///{BASE_DIR / 'app.db'}",
        conn_max_age=600,
    )
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True

# One app-wide cap applied uniformly to every user and every shelf (AC-038, AC-039):
# changing the environment variable changes the limit everywhere, never per-user.
MAX_BOOKS_PER_SHELF = int(os.getenv("MAX_BOOKS_PER_SHELF", "50"))

# The SPA runs on a different origin than the API, so the browser refuses its calls
# unless that origin is allowed here. In development that is the Vite dev server; when
# deployed, the platform injects the frontend's real URL as ALLOWED_ORIGINS (comma
# separated).
_DEV_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
CORS_ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()
] or _DEV_ORIGINS
CORS_ALLOW_CREDENTIALS = True

# JSON in and out, and no authentication yet: the views are stubs until a ticket
# implements them, and the tickets decide how each one is protected.
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,
    # drf-spectacular writes the OpenAPI document (scripts/export_openapi.py).
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "book2 vue django",
    "VERSION": "1.0.0",
}
