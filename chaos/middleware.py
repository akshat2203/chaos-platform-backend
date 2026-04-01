"""Inject random latency and synthetic failures for incoming HTTP requests.

Reads the latest active :class:`chaos.models.ChaosConfig` from the database.
Skips admin and static paths to keep operations usable.
"""

from __future__ import annotations

import logging
import random
import time
from typing import Callable

from django.conf import settings
from django.http import HttpRequest, HttpResponse

logger = logging.getLogger(__name__)


class ChaosInjectionMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if not getattr(settings, "CHAOS_MIDDLEWARE_ENABLED", True):
            return self.get_response(request)
        if self._should_skip(request):
            return self.get_response(request)

        # Lazy import to avoid AppRegistryNotReady during Django startup.
        from chaos.models import ChaosConfig

        try:
            cfg = (
                ChaosConfig.objects.filter(is_active=True)
                .order_by("-id")
                .first()
            )
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("Chaos middleware DB read failed: %s", exc)
            return self.get_response(request)

        if cfg is None:
            return self.get_response(request)

        # Random failure first (no delay if we short-circuit).
        if random.random() < cfg.failure_probability:
            return HttpResponse(
                "Chaos injection: simulated server error",
                status=500,
                content_type="text/plain",
            )

        if random.random() < cfg.delay_probability:
            lo, hi = float(cfg.min_delay), float(cfg.max_delay)
            if hi < lo:
                lo, hi = hi, lo
            delay = random.uniform(lo, hi)
            time.sleep(delay)

        return self.get_response(request)

    @staticmethod
    def _should_skip(request: HttpRequest) -> bool:
        path = request.path
        prefixes = getattr(
            settings,
            "CHAOS_SKIP_PATH_PREFIXES",
            ("/admin/", "/static/", "/api/"),
        )
        return any(path.startswith(p) for p in prefixes)
