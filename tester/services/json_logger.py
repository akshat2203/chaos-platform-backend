"""Append-only JSON lines log for observability and AI pipelines."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from django.conf import settings


def _log_path() -> Path:
    base = getattr(settings, "CHAOS_JSON_LOG_PATH", None)
    if base is not None:
        return Path(base)
    return Path(settings.BASE_DIR) / "logs" / "chaos_tests.jsonl"


def append_test_log(entry: Mapping[str, Any]) -> None:
    """Write one JSON object per line with UTC timestamp."""
    path = _log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **dict(entry),
    }
    line = json.dumps(record, default=str) + "\n"
    with path.open("a", encoding="utf-8") as f:
        f.write(line)
