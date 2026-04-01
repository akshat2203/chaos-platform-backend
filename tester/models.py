"""Persisted chaos test runs for dashboards and future AI analysis."""

from __future__ import annotations

from django.db import models


class TestRun(models.Model):
    """One execution of ``run_test`` against a URL."""

    url = models.URLField(max_length=2048)
    total_requests = models.PositiveIntegerField()
    success = models.PositiveIntegerField()
    fail = models.PositiveIntegerField()
    avg_response_time = models.FloatField()
    error_rate = models.FloatField()
    status = models.CharField(max_length=16)
    scenario = models.CharField(max_length=64, blank=True, default="")
    chaos_enabled = models.BooleanField(default=False)
    # Full engine payload for replay / ML features
    metrics_json = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"TestRun({self.url!s}, {self.status}, {self.created_at})"
