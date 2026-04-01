"""Request validation for chaos test APIs."""

from __future__ import annotations

from rest_framework import serializers


class SingleChaosTestSerializer(serializers.Serializer):
    url = serializers.URLField()
    requests = serializers.IntegerField(required=False, default=50, min_value=1)
    timeout = serializers.FloatField(required=False, default=2.0, min_value=0.01)
    failure_rate = serializers.FloatField(
        required=False, default=0.0, min_value=0.0, max_value=1.0
    )
    random_delay = serializers.BooleanField(required=False, default=False)
    chaos_enabled = serializers.BooleanField(required=False, default=False)
    scenario = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Optional: payment_failure | slow_db | timeout (when chaos_enabled)",
    )


class BatchChaosTestSerializer(serializers.Serializer):
    """Multiple targets; each item follows single-test fields."""

    apis = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
    )
    chaos_enabled = serializers.BooleanField(
        required=False,
        allow_null=True,
        help_text="If set, applies to any api item missing chaos_enabled.",
    )
