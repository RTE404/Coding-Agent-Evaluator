"""
Correctness evaluator — compares agent outputs against the reference solution.

Scoring
───────
  score = (passed / total) × 100

Failure breakdown
─────────────────
Each failed test case is categorised into one of the failure types
defined in core.runner (wrong_answer, runtime_exception, timeout, …).
"""

from __future__ import annotations

from typing import Any, Optional

from core.models import CorrectnessResult
from core.runner import (
    FAILURE_WRONG_ANSWER,
    FAILURE_RUNTIME_EXCEPTION,
    FAILURE_TIMEOUT,
    FAILURE_EMPTY_OUTPUT,
)


def evaluate_correctness(
    reference_results: list[tuple[Any, float, int, Optional[str], str]],
    agent_results: list[tuple[Any, float, int, Optional[str], str]],
) -> CorrectnessResult:
    """
    Compare agent outputs against reference outputs test-by-test.

    Parameters
    ──────────
    reference_results / agent_results :
        Lists of (result, runtime, memory, error, failure_type) tuples
        produced by core.runner.run_tests_sequentially().

    Returns
    ───────
    CorrectnessResult with score, pass count, and per-type failure breakdown.
    """
    if not reference_results or not agent_results:
        return CorrectnessResult(
            score=0.0, passed=0, total=0,
            failure_breakdown={}
        )

    total = len(reference_results)
    passed = 0
    failure_breakdown: dict[str, int] = {}

    for ref, agent in zip(reference_results, agent_results):
        ref_val, _, _, ref_err, _ = ref
        agent_val, _, _, agent_err, agent_ftype = agent

        # Reference failed → skip this test case (don't penalise the agent)
        if ref_err is not None:
            total -= 1
            continue

        if agent_err is not None:
            failure_breakdown[agent_ftype] = failure_breakdown.get(agent_ftype, 0) + 1
        elif not _values_equal(ref_val, agent_val):
            failure_breakdown[FAILURE_WRONG_ANSWER] = (
                failure_breakdown.get(FAILURE_WRONG_ANSWER, 0) + 1
            )
        else:
            passed += 1

    if total == 0:
        return CorrectnessResult(score=0.0, passed=0, total=0, failure_breakdown={})

    score = (passed / total) * 100.0
    return CorrectnessResult(
        score=round(score, 2),
        passed=passed,
        total=total,
        failure_breakdown=failure_breakdown,
    )


# ─────────────────────────────────────────────────────────────
# Value comparison helpers
# ─────────────────────────────────────────────────────────────

def _values_equal(ref: Any, agent: Any) -> bool:
    """
    Deep-equal comparison that handles common output shapes:
      - primitives (int, float, bool, str, None)
      - lists / tuples (order-sensitive)
      - dicts
      - sets
      - lists of lists (sorted before comparison for unordered results)
    """
    if type(ref) != type(agent):
        # Allow int/float coercion
        try:
            return float(ref) == float(agent)
        except (TypeError, ValueError):
            return False

    if isinstance(ref, list) and ref and isinstance(ref[0], list):
        # List of lists — sort both to handle unordered results (e.g. group_anagrams)
        try:
            return sorted(sorted(r) for r in ref) == sorted(sorted(a) for a in agent)
        except TypeError:
            pass

    return ref == agent
