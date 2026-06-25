"""
Runtime evaluator — scores the agent based on how its execution time
compares to the reference solution's execution time.

Scoring formula
───────────────
  ratio = ref_total_time / agent_total_time
  score = min(100, ratio × 100)

  ratio > 1  →  agent is faster than reference → score > 100 → capped at 100
  ratio = 1  →  equal speed → score = 100
  ratio < 1  →  agent is slower → score < 100
"""

from __future__ import annotations

from typing import Any, Optional

from core.models import RuntimeResult
from utils.timer import seconds_to_ms


def evaluate_runtime(
    reference_results: list[tuple[Any, float, int, Optional[str], str]],
    agent_results: list[tuple[Any, float, int, Optional[str], str]],
) -> RuntimeResult:
    """
    Score the agent's runtime relative to the reference implementation.

    Only successful runs (no errors) are included in the computation
    to avoid skewing the average with outliers from failed test cases.
    """
    if not reference_results or not agent_results:
        return RuntimeResult(
            score=0.0, agent_avg_ms=0.0, ref_avg_ms=0.0,
            ratio=0.0, agent_total_ms=0.0, ref_total_ms=0.0,
        )

    ref_times: list[float] = []
    agent_times: list[float] = []

    for ref, agent in zip(reference_results, agent_results):
        _, ref_rt, _, ref_err, _ = ref
        _, agent_rt, _, agent_err, _ = agent
        # Only count pairs where both ran without error
        if ref_err is None and agent_err is None:
            ref_times.append(ref_rt)
            agent_times.append(agent_rt)

    if not ref_times or not agent_times:
        return RuntimeResult(
            score=0.0, agent_avg_ms=0.0, ref_avg_ms=0.0,
            ratio=0.0, agent_total_ms=0.0, ref_total_ms=0.0,
        )

    total_ref   = sum(ref_times)
    total_agent = sum(agent_times)

    ratio = total_ref / total_agent if total_agent > 0 else 1.0
    score = min(100.0, max(0.0, ratio * 100.0))

    n = len(ref_times)
    avg_ref_ms   = seconds_to_ms(total_ref   / n)
    avg_agent_ms = seconds_to_ms(total_agent / n)

    return RuntimeResult(
        score=round(score, 2),
        agent_avg_ms=round(avg_agent_ms, 4),
        ref_avg_ms=round(avg_ref_ms, 4),
        ratio=round(ratio, 4),
        agent_total_ms=round(seconds_to_ms(total_agent), 4),
        ref_total_ms=round(seconds_to_ms(total_ref), 4),
    )
