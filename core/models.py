"""
Shared dataclasses for the entire evaluation framework.

All data flowing between components is typed here.  No raw dicts
are passed between modules — everything uses these dataclasses.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# ─────────────────────────────────────────────────────────────
# Benchmark specification  (produced by the loader)
# ─────────────────────────────────────────────────────────────

@dataclass
class BenchmarkSpec:
    """Fully-validated metadata for a single benchmark problem."""
    id: str
    title: str
    topic: str
    subtopic: str
    difficulty: str
    tags: list[str]
    function_signature: str
    optimal_time: str
    optimal_space: str
    weight: float
    constraints: dict[str, Any]
    num_test_cases: int
    benchmark_dir: str   # absolute path to the problem directory


# ─────────────────────────────────────────────────────────────
# Evaluation job  (produced by the scheduler)
# ─────────────────────────────────────────────────────────────

@dataclass
class EvaluationJob:
    """A single (agent, problem) unit of work."""
    agent_name: str
    benchmark: BenchmarkSpec
    solution_path: str


# ─────────────────────────────────────────────────────────────
# Per-evaluator results
# ─────────────────────────────────────────────────────────────

@dataclass
class CorrectnessResult:
    score: float              # 0–100
    passed: int
    total: int
    failure_breakdown: dict[str, int] = field(default_factory=dict)
    # keys: "wrong_answer" | "runtime_exception" | "timeout" |
    #        "syntax_error" | "empty_output"


@dataclass
class RuntimeResult:
    score: float              # 0–100
    agent_avg_ms: float
    ref_avg_ms: float
    ratio: float              # ref_time / agent_time  (>1 = agent faster)
    agent_total_ms: float
    ref_total_ms: float


@dataclass
class OptimalityResult:
    score: float              # 0–100
    detected_time_complexity: str
    detected_space_complexity: str
    reasoning: str


@dataclass
class QualityResult:
    score: float              # 0–100
    cyclomatic_complexity_score: float
    lint_score: float
    llm_score: float
    lint_error_count: int
    avg_cyclomatic_complexity: float


# ─────────────────────────────────────────────────────────────
# Per-problem result  (aggregated from all evaluators)
# ─────────────────────────────────────────────────────────────

@dataclass
class ProblemResult:
    agent: str
    problem_id: str
    problem_title: str
    topic: str
    subtopic: str
    difficulty: str
    weight: float
    tags: list[str]

    correctness: CorrectnessResult
    runtime: RuntimeResult
    optimality: OptimalityResult
    quality: QualityResult

    final_score: float                 # weighted composite
    evaluation_timestamp: str          # ISO-8601
    execution_duration_seconds: float  # wall-clock time for full evaluation


# ─────────────────────────────────────────────────────────────
# Per-agent report  (produced by the analytics engine)
# ─────────────────────────────────────────────────────────────

@dataclass
class AgentReport:
    agent: str
    results: list[ProblemResult]

    # Aggregated analytics
    overall_score: float
    avg_correctness: float
    avg_runtime: float
    avg_optimality: float
    avg_quality: float

    topic_scores: dict[str, float]       # topic → weighted avg final score
    difficulty_scores: dict[str, float]  # difficulty → weighted avg final score
    failure_analysis: dict[str, float]   # failure_type → percentage
    performance_stats: dict[str, Any]    # best/worst/median/variance/consistency
    runtime_stats: dict[str, Any]        # avg/min/max/p50/p95 in ms
    quality_stats: dict[str, Any]        # avg cc / lint errors / llm score

    strengths: list[str]         # topics scoring above STRENGTH_THRESHOLD
    weaknesses: list[str]        # topics scoring below WEAKNESS_THRESHOLD
    recommendations: list[str]   # actionable text recommendations

    timestamp: str               # ISO-8601 report generation time
    total_problems: int
    problems_skipped: int        # no solution file found
