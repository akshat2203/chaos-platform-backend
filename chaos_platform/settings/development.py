"""Local development defaults."""

from __future__ import annotations

import os

from .base import *  # noqa: F403

DEBUG = True

# Dev-friendly: allow all hosts if explicitly requested (e.g. LAN testing).
if os.environ.get("DJANGO_DEV_ALL_HOSTS", "").lower() in ("1", "true", "yes"):
    ALLOWED_HOSTS = ["*"]  # noqa: F405
