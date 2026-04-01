"""HTTP chaos load-test engine: reusable from APIs, tasks, or management commands."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Literal, TypedDict

import requests


class ChaosTestResult(TypedDict):
    """Structured result; JSON-serializable for REST and file logs."""

    total_requests: int
    success: int
    fail: int
    avg_response_time: float
    error_rate: float
    status: Literal["OK", "SLOW", "UNSTABLE"]


@dataclass
class ChaosTestConfig:
    """Input validation container for ``run_test``."""

    url: str
    total_requests: int = 50
    timeout: float = 2.0
    random_delay: bool = False
    failure_rate: float = 0.0

    def validate(self) -> None:
        if self.total_requests <= 0:
            raise ValueError("total_requests must be a positive integer")
        if self.timeout <= 0:
            raise ValueError("timeout must be greater than 0")
        if not (0.0 <= self.failure_rate <= 1.0):
            raise ValueError("failure_rate must be between 0.0 and 1.0")


def _determine_status(
    avg_response_time: float,
    error_rate: float,
) -> Literal["OK", "SLOW", "UNSTABLE"]:
    if error_rate > 0.2:
        return "UNSTABLE"
    if avg_response_time > 1.0:
        return "SLOW"
    return "OK"


def result_to_api_json(result: ChaosTestResult) -> Dict[str, Any]:
    """Shape returned by REST handlers (matches product contract)."""
    return {
        "success": result["success"],
        "fail": result["fail"],
        "avg_response_time": round(result["avg_response_time"], 4),
        "error_rate": round(result["error_rate"], 4),
        "status": result["status"],
    }


def run_test(
    url: str,
    total_requests: int = 50,
    timeout: float = 2.0,
    random_delay: bool = False,
    failure_rate: float = 0.0,
) -> ChaosTestResult:
    """Send many GETs, measure latency, apply optional client-side chaos.

    Returns a dict suitable for JSON encoding and DB storage.
    """
    config = ChaosTestConfig(
        url=url,
        total_requests=total_requests,
        timeout=timeout,
        random_delay=random_delay,
        failure_rate=failure_rate,
    )
    config.validate()

    success_count = 0
    failure_count = 0
    response_times: List[float] = []

    for _ in range(config.total_requests):
        if config.random_delay:
            time.sleep(random.uniform(0.0, 2.0))

        if config.failure_rate > 0.0 and random.random() < config.failure_rate:
            failure_count += 1
            continue

        start = time.perf_counter()
        try:
            response = requests.get(config.url, timeout=config.timeout)
            elapsed = time.perf_counter() - start
            response_times.append(elapsed)

            if response.status_code == 200:
                success_count += 1
            else:
                failure_count += 1
        except (requests.Timeout, requests.RequestException):
            elapsed = time.perf_counter() - start
            response_times.append(elapsed)
            failure_count += 1

    total_recorded = success_count + failure_count
    total_for_stats = max(total_recorded, 1)

    avg_response_time = (
        sum(response_times) / len(response_times) if response_times else 0.0
    )
    error_rate = failure_count / total_for_stats

    status = _determine_status(
        avg_response_time=avg_response_time,
        error_rate=error_rate,
    )

    return {
        "total_requests": config.total_requests,
        "success": success_count,
        "fail": failure_count,
        "avg_response_time": avg_response_time,
        "error_rate": error_rate,
        "status": status,
    }
