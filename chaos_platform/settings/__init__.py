"""
Resolve settings module from ``DJANGO_ENV``:

- ``development`` (default): local SQLite, DEBUG on
- ``production``: requires ``DJANGO_SECRET_KEY``, DEBUG off
"""

from __future__ import annotations

import os

_env = os.environ.get("DJANGO_ENV", "development").lower()

if _env == "production":
    from .production import *  # noqa: F403, F401
else:
    from .development import *  # noqa: F403, F401
