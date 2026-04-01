"""Thin REST views; business logic lives in ``api.services``."""

from __future__ import annotations

import logging

from django.db import connection
from django.http import JsonResponse
from django.views import View
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from api.serializers import BatchChaosTestSerializer, SingleChaosTestSerializer
from api.services import test_service

logger = logging.getLogger(__name__)


class HealthLiveView(View):
    """Liveness probe: process is up (no DB check)."""

    def get(self, request):  # noqa: ANN001
        return JsonResponse(
            {"status": "ok", "service": "chaos_platform"},
            status=200,
        )


class HealthReadyView(View):
    """Readiness probe: database connectivity."""

    def get(self, request):  # noqa: ANN001
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            logger.exception("Readiness check failed")
            return JsonResponse(
                {"status": "not_ready", "database": "unavailable"},
                status=503,
            )
        return JsonResponse({"status": "ready", "database": "ok"}, status=200)


class ChaosTestView(APIView):
    """POST /api/test/ — run one load test."""

    def post(self, request: Request) -> Response:
        ser = SingleChaosTestSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            body = test_service.execute_single_test(ser.validated_data)
            return Response(body, status=status.HTTP_200_OK)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as exc:  # pragma: no cover
            logger.exception("Chaos test failed: %s", exc)
            return Response(
                {"detail": "Internal error running chaos test."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ChaosBatchTestView(APIView):
    """POST /api/test/config/ — run many URL configs."""

    def post(self, request: Request) -> Response:
        ser = BatchChaosTestSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

        apis_raw = request.data.get("apis") or []
        global_ce = ser.validated_data.get("chaos_enabled")

        normalized: list[dict] = []
        for raw_item in apis_raw:
            if not isinstance(raw_item, dict):
                return Response(
                    {"apis": "Each item must be an object."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            item = dict(raw_item)
            if global_ce is not None and "chaos_enabled" not in raw_item:
                item["chaos_enabled"] = global_ce

            inner = SingleChaosTestSerializer(data=item)
            if not inner.is_valid():
                return Response(
                    {"apis": inner.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            normalized.append(inner.validated_data)

        try:
            report = test_service.execute_batch_tests(
                normalized,
                global_chaos_enabled=None,
            )
            return Response(report, status=status.HTTP_200_OK)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as exc:  # pragma: no cover
            logger.exception("Batch chaos test failed: %s", exc)
            return Response(
                {"detail": "Internal error running batch chaos tests."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
