"""Production / container deployment."""

from __future__ import annotations

import os

from .base import *  # noqa: F403
from .base import require_env

DEBUG = False

SECRET_KEY = require_env("DJANGO_SECRET_KEY")

# Trust reverse proxy (nginx) for Host / scheme.
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Opt-in when TLS terminates in front of nginx / the app.
if os.environ.get("DJANGO_USE_TLS", "").lower() in ("1", "true", "yes"):
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

if os.environ.get("DJANGO_SECURE_SSL_REDIRECT", "").lower() in ("1", "true", "yes"):
    SECURE_SSL_REDIRECT = True
