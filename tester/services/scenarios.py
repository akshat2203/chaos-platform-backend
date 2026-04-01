"""Named chaos scenarios for API-driven tests.

Maps scenario keys to default engine parameters. Callers can override
via request body; ``chaos_enabled`` gates whether scenario defaults apply.
"""

from __future__ import annotations

from typing import Any, Dict, Final, TypedDict


class ScenarioParams(TypedDict, total=False):
    """Subset of parameters merged into API payload before ``run_test``."""

    total_requests: int
    timeout: float
    failure_rate: float
    random_delay: bool


# Presets: tune to mimic payment failures, slow DB, and aggressive timeouts.
SCENARIOS: Final[Dict[str, ScenarioParams]] = {
    "payment_failure": {
        "total_requests": 40,
        "timeout": 3.0,
        "failure_rate": 0.35,
        "random_delay": False,
    },
    "slow_db": {
        "total_requests": 30,
        "timeout": 5.0,
        "failure_rate": 0.05,
        "random_delay": True,
    },
    "timeout": {
        "total_requests": 60,
        "timeout": 0.8,
        "failure_rate": 0.15,
        "random_delay": True,
    },
}


def resolve_scenario(
    scenario: str | None,
    chaos_enabled: bool,
) -> ScenarioParams:
    """Return scenario defaults, or empty dict if disabled / unknown."""
    if not chaos_enabled or not scenario:
        return {}
    key = scenario.strip().lower()
    if key not in SCENARIOS:
        return {}
    return dict(SCENARIOS[key])


def merge_params(
    base: Dict[str, Any],
    scenario_defaults: ScenarioParams,
) -> Dict[str, Any]:
    """Scenario defaults apply first; explicit request keys override."""
    merged: Dict[str, Any] = {**scenario_defaults, **base}
    return merged
