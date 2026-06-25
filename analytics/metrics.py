"""
Pure metric computation functions — stateless, fully testable.

All functions accept a list of ProblemResult objects and return
plain Python dicts or scalars.  No side effects.
"""

from __future__ import annotations

import math
import statistics
from typing import Any

from core.models import ProblemResult


# ─────────────────────────────────────────────────────────────
# Overall metrics
# ─────────────────────────────────────────────────────────────

def compute_overall_score(results: list[ProblemResult]) -> float:
    """Weighted average of final_score across all problems."""
    return _weighted_avg(results, lambda r: r.final_score)


def compute_avg_correctness(results: list[ProblemResult]) -> float:
    return _weighted_avg(results, lambda r: r.correctness.score)


def compute_avg_runtime(results: list[ProblemResult]) -> float:
    return _weighted_avg(results, lambda r: r.runtime.score)


def compute_avg_optimality(results: list[ProblemResult]) -> float:
    return _weighted_avg(results, lambda r: r.optimality.score)


def compute_avg_quality(results: list[ProblemResult]) -> float:
    return _weighted_avg(results, lambda r: r.quality.score)


# ─────────────────────────────────────────────────────────────
# Topic & difficulty breakdowns
# ─────────────────────────────────────────────────────────────

def compute_topic_scores(results: list[ProblemResult]) -> dict[str, float]:
    """Weighted avg final_score per topic."""
    return _group_weighted_avg(results, key=lambda r: r.topic)


def compute_difficulty_scores(results: list[ProblemResult]) -> dict[str, float]:
    """Weighted avg final_score per difficulty level."""
    return _group_weighted_avg(results, key=lambda r: r.difficulty)


# ─────────────────────────────────────────────────────────────
# Failure analysis
# ─────────────────────────────────────────────────────────────

def compute_failure_distribution(results: list[ProblemResult]) -> dict[str, float]:
    """
    Returns failure_type → percentage of all test cases that failed with that type.
    """
    total_failures: dict[str, int] = {}
    grand_total_failures = 0

    for r in results:
        for ftype, count in r.correctness.failure_breakdown.items():
            total_failures[ftype] = total_failures.get(ftype, 0) + count
            grand_total_failures += count

    if grand_total_failures == 0:
        return {}

    return {
        k: round(v / grand_total_failures * 100, 2)
        for k, v in sorted(total_failures.items(), key=lambda x: -x[1])
    }


# ─────────────────────────────────────────────────────────────
# Performance statistics
# ─────────────────────────────────────────────────────────────

def compute_performance_stats(results: list[ProblemResult]) -> dict[str, Any]:
    """
    Best / worst / median / variance / consistency across problems.
    """
    if not results:
        return {}

    scores = [r.final_score for r in results]
    best_r  = max(results, key=lambda r: r.final_score)
    worst_r = min(results, key=lambda r: r.final_score)

    mean_score = statistics.mean(scores)
    variance   = statistics.pvariance(scores)
    std_dev    = math.sqrt(variance)
    consistency = max(0.0, 1.0 - (std_dev / mean_score if mean_score > 0 else 0))

    return {
        "best_problem":       best_r.problem_title,
        "best_score":         best_r.final_score,
        "worst_problem":      worst_r.problem_title,
        "worst_score":        worst_r.final_score,
        "median_score":       round(statistics.median(scores), 2),
        "mean_score":         round(mean_score, 2),
        "variance":           round(variance, 4),
        "std_dev":            round(std_dev, 4),
        "consistency_score":  round(consistency * 100, 2),
    }


# ─────────────────────────────────────────────────────────────
# Runtime statistics
# ─────────────────────────────────────────────────────────────

def compute_runtime_stats(results: list[ProblemResult]) -> dict[str, Any]:
    """Average / min / max / p50 / p95 agent execution time in ms."""
    if not results:
        return {}

    times = [r.runtime.agent_avg_ms for r in results]
    times_s = sorted(times)
    n = len(times_s)

    def percentile(p: float) -> float:
        idx = max(0, min(n - 1, int(p / 100 * n)))
        return round(times_s[idx], 4)

    fastest = min(results, key=lambda r: r.runtime.agent_avg_ms)
    slowest = max(results, key=lambda r: r.runtime.agent_avg_ms)

    return {
        "avg_ms":       round(statistics.mean(times), 4),
        "min_ms":       round(min(times), 4),
        "max_ms":       round(max(times), 4),
        "p50_ms":       percentile(50),
        "p95_ms":       percentile(95),
        "fastest_problem": fastest.problem_title,
        "slowest_problem": slowest.problem_title,
    }


# ─────────────────────────────────────────────────────────────
# Quality statistics
# ─────────────────────────────────────────────────────────────

def compute_quality_stats(results: list[ProblemResult]) -> dict[str, Any]:
    """Aggregate quality sub-scores across all problems."""
    if not results:
        return {}

    return {
        "avg_quality_score":      round(statistics.mean(r.quality.score for r in results), 2),
        "avg_lint_errors":        round(statistics.mean(r.quality.lint_error_count for r in results), 2),
        "avg_cyclomatic_complexity": round(statistics.mean(r.quality.avg_cyclomatic_complexity for r in results), 2),
        "avg_llm_score":          round(statistics.mean(r.quality.llm_score for r in results), 2),
    }


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def _weighted_avg(results: list[ProblemResult], score_fn) -> float:
    if not results:
        return 0.0
    total_weight = sum(r.weight for r in results)
    if total_weight == 0:
        return 0.0
    return round(
        sum(score_fn(r) * r.weight for r in results) / total_weight,
        2,
    )


def _group_weighted_avg(results: list[ProblemResult], key) -> dict[str, float]:
    groups: dict[str, list[ProblemResult]] = {}
    for r in results:
        k = key(r)
        groups.setdefault(k, []).append(r)
    return {k: _weighted_avg(v, lambda r: r.final_score) for k, v in sorted(groups.items())}
