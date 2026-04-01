"""Runtime chaos configuration for middleware (DB-driven)."""

from __future__ import annotations

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class ChaosConfig(models.Model):
    """Single active row typically used; ``is_active`` gates middleware."""

    delay_probability = models.FloatField(
        default=0.2,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Probability that a request is delayed before handling.",
    )
    failure_probability = models.FloatField(
        default=0.1,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Probability of returning HTTP 500 (chaos failure).",
    )
    min_delay = models.FloatField(
        default=1.0,
        help_text="Minimum artificial delay in seconds (inclusive).",
    )
    max_delay = models.FloatField(
        default=3.0,
        help_text="Maximum artificial delay in seconds (inclusive).",
    )
    is_active = models.BooleanField(
        default=False,
        help_text="When True, middleware reads this row (latest active wins).",
    )

    class Meta:
        verbose_name = "Chaos configuration"
        verbose_name_plural = "Chaos configurations"

    def __str__(self) -> str:
        return f"ChaosConfig(active={self.is_active}, delay={self.delay_probability}, fail={self.failure_probability})"
