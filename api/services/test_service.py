"""Orchestrate chaos tests: merge scenarios, run engine, persist + file log."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from django.db import transaction

from tester.models import TestRun
from tester.services.engine import ChaosTestResult, result_to_api_json, run_test
from tester.services.json_logger import append_test_log
from tester.services.scenarios import merge_params, resolve_scenario


def _normalize_single_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    """Map API field names to engine kwargs."""
    out = dict(data)
    if "requests" in out and "total_requests" not in out:
        out["total_requests"] = int(out.pop("requests"))
    return out


def execute_single_test(
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    """Run one test from validated serializer data."""
    chaos_enabled = bool(payload.get("chaos_enabled", False))
    scenario = payload.get("scenario")
    if isinstance(scenario, str):
        scenario = scenario.strip() or None
    else:
        scenario = None

    scenario_defaults = resolve_scenario(scenario, chaos_enabled)
    merged = merge_params(_normalize_single_payload(payload), scenario_defaults)

    url = merged["url"]
    total_requests = int(merged.get("total_requests", 50))
    timeout = float(merged.get("timeout", 2.0))
    random_delay = bool(merged.get("random_delay", False))
    failure_rate = float(merged.get("failure_rate", 0.0))

    result: ChaosTestResult = run_test(
        url=url,
        total_requests=total_requests,
        timeout=timeout,
        random_delay=random_delay,
        failure_rate=failure_rate,
    )

    api_body = result_to_api_json(result)
    _persist_and_log(
        result=result,
        url=url,
        scenario=scenario or "",
        chaos_enabled=chaos_enabled,
    )
    return api_body


def execute_batch_tests(
    apis: List[Dict[str, Any]],
    global_chaos_enabled: Optional[bool] = None,
) -> Dict[str, Any]:
    """Run multiple URL configs.

    ``global_chaos_enabled`` is applied in the view layer before validation;
    kept for callers that merge defaults programmatically.
    """
    results: List[Dict[str, Any]] = []
    total_success = 0
    total_fail = 0
    weighted_time_sum = 0.0
    count_runs = 0

    for item in apis:
        if global_chaos_enabled is not None and "chaos_enabled" not in item:
            item = {**item, "chaos_enabled": global_chaos_enabled}
        body = execute_single_test(item)
        results.append({"url": item.get("url"), **body})
        total_success += body["success"]
        total_fail += body["fail"]
        weighted_time_sum += body["avg_response_time"]
        count_runs += 1

    avg_of_avgs = weighted_time_sum / count_runs if count_runs else 0.0
    summary = {
        "runs": count_runs,
        "total_success": total_success,
        "total_fail": total_fail,
        "avg_response_time_across_runs": round(avg_of_avgs, 4),
    }
    return {"summary": summary, "results": results}


def _persist_and_log(
    result: ChaosTestResult,
    url: str,
    scenario: str,
    chaos_enabled: bool,
) -> None:
    """Save TestRun and append JSONL."""
    metrics = dict(result)
    with transaction.atomic():
        TestRun.objects.create(
            url=url,
            total_requests=result["total_requests"],
            success=result["success"],
            fail=result["fail"],
            avg_response_time=result["avg_response_time"],
            error_rate=result["error_rate"],
            status=result["status"],
            scenario=scenario,
            chaos_enabled=chaos_enabled,
            metrics_json=metrics,
        )
    append_test_log(
        {
            "type": "chaos_test",
            "url": url,
            "scenario": scenario,
            "chaos_enabled": chaos_enabled,
            "metrics": metrics,
        }
    )
