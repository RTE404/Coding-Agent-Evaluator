"""
JSON report — structured dump of AgentReport for machine consumption.
"""

from __future__ import annotations

import dataclasses
import json

from core.models import AgentReport, ProblemResult
from reports.base import ReportGenerator


class JsonReport(ReportGenerator):

    @property
    def extension(self) -> str:
        return "json"

    def generate(self, report: AgentReport) -> str:
        data = {
            "agent": report.agent,
            "timestamp": report.timestamp,
            "total_problems": report.total_problems,
            "problems_skipped": report.problems_skipped,
            "overall_score": report.overall_score,
            "avg_correctness": report.avg_correctness,
            "avg_runtime": report.avg_runtime,
            "avg_optimality": report.avg_optimality,
            "avg_quality": report.avg_quality,
            "topic_scores": report.topic_scores,
            "difficulty_scores": report.difficulty_scores,
            "failure_analysis": report.failure_analysis,
            "performance_stats": report.performance_stats,
            "runtime_stats": report.runtime_stats,
            "quality_stats": report.quality_stats,
            "strengths": report.strengths,
            "weaknesses": report.weaknesses,
            "recommendations": report.recommendations,
            "results": [_result_to_dict(r) for r in report.results],
        }
        return json.dumps(data, indent=2, default=str)


def _result_to_dict(r: ProblemResult) -> dict:
    return {
        "problem_id": r.problem_id,
        "problem_title": r.problem_title,
        "topic": r.topic,
        "subtopic": r.subtopic,
        "difficulty": r.difficulty,
        "weight": r.weight,
        "tags": r.tags,
        "final_score": r.final_score,
        "evaluation_timestamp": r.evaluation_timestamp,
        "execution_duration_seconds": r.execution_duration_seconds,
        "correctness": dataclasses.asdict(r.correctness),
        "runtime": dataclasses.asdict(r.runtime),
        "optimality": dataclasses.asdict(r.optimality),
        "quality": dataclasses.asdict(r.quality),
    }
