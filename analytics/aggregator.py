"""
ResultAggregator — consumes a flat list of ProblemResult objects and
produces a fully populated AgentReport for each agent.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from core.models import AgentReport, ProblemResult
from analytics.metrics import (
    compute_overall_score,
    compute_avg_correctness,
    compute_avg_runtime,
    compute_avg_optimality,
    compute_avg_quality,
    compute_topic_scores,
    compute_difficulty_scores,
    compute_failure_distribution,
    compute_performance_stats,
    compute_runtime_stats,
    compute_quality_stats,
)
from analytics.insights import (
    compute_strengths,
    compute_weaknesses,
    compute_recommendations,
)
from core.loader import BenchmarkLoader
from utils.logger import logger


class ResultAggregator:
    """
    Aggregates ProblemResult lists into AgentReport objects.

    Usage::

        aggregator = ResultAggregator(all_benchmarks)
        reports = aggregator.build_reports(results, skipped_counts)
    """

    def __init__(self, total_benchmarks: Optional[list] = None) -> None:
        # Used to compute "problems_skipped" per agent
        self._total = len(total_benchmarks) if total_benchmarks else 0

    def build_reports(
        self,
        results: list[ProblemResult],
        skipped_counts: Optional[dict[str, int]] = None,
    ) -> dict[str, AgentReport]:
        """
        Group results by agent and produce one AgentReport per agent.

        Parameters
        ──────────
        results        – all ProblemResult objects from the scheduler
        skipped_counts – optional dict mapping agent_name → number of
                         problems skipped (no solution file found)
        """
        agents: dict[str, list[ProblemResult]] = {}
        for r in results:
            agents.setdefault(r.agent, []).append(r)

        reports: dict[str, AgentReport] = {}
        for agent, agent_results in agents.items():
            skipped = (skipped_counts or {}).get(agent, 0)
            reports[agent] = self._build_one(agent, agent_results, skipped)
            logger.info(
                "Report built for '%s': overall=%.1f%%  problems=%d",
                agent, reports[agent].overall_score, len(agent_results),
            )

        return reports

    def _build_one(
        self,
        agent: str,
        results: list[ProblemResult],
        skipped: int,
    ) -> AgentReport:
        topic_scores      = compute_topic_scores(results)
        difficulty_scores = compute_difficulty_scores(results)
        failure_dist      = compute_failure_distribution(results)
        avg_quality       = compute_avg_quality(results)
        avg_optimality    = compute_avg_optimality(results)

        return AgentReport(
            agent=agent,
            results=results,
            overall_score=compute_overall_score(results),
            avg_correctness=compute_avg_correctness(results),
            avg_runtime=compute_avg_runtime(results),
            avg_optimality=avg_optimality,
            avg_quality=avg_quality,
            topic_scores=topic_scores,
            difficulty_scores=difficulty_scores,
            failure_analysis=failure_dist,
            performance_stats=compute_performance_stats(results),
            runtime_stats=compute_runtime_stats(results),
            quality_stats=compute_quality_stats(results),
            strengths=compute_strengths(topic_scores),
            weaknesses=compute_weaknesses(topic_scores),
            recommendations=compute_recommendations(
                topic_scores, difficulty_scores,
                failure_dist, avg_quality, avg_optimality,
            ),
            timestamp=datetime.now(timezone.utc).isoformat(),
            total_problems=len(results),
            problems_skipped=skipped,
        )
