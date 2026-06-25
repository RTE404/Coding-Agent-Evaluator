"""
JSON storage backend — persists all results to a single results.json file.

Thread-safety
─────────────
A threading.Lock serialises concurrent writes.  Reads reload the file
from disk each time so they always see the latest state.
"""

from __future__ import annotations

import dataclasses
import json
import threading
from pathlib import Path
from typing import Any, Optional

from config.settings import RESULTS_JSON
from core.models import (
    BenchmarkSpec,
    CorrectnessResult,
    OptimalityResult,
    ProblemResult,
    QualityResult,
    RuntimeResult,
)
from storage.base import StorageBackend
from utils.logger import logger


class JsonBackend(StorageBackend):
    """Append-friendly JSON file storage."""

    def __init__(self, path: Optional[Path] = None) -> None:
        self._path = Path(path) if path else RESULTS_JSON
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    # ── Write ──────────────────────────────────────────────────

    def save_result(self, result: ProblemResult) -> None:
        self.save_results([result])

    def save_results(self, results: list[ProblemResult]) -> None:
        with self._lock:
            existing = self._read_raw()
            existing.extend(_to_dict(r) for r in results)
            self._write_raw(existing)
        logger.debug("Saved %d result(s) to %s", len(results), self._path)

    # ── Read ───────────────────────────────────────────────────

    def load_results(
        self,
        agent: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
    ) -> list[ProblemResult]:
        raw = self._read_raw()
        results = [_from_dict(r) for r in raw if r]
        if agent:
            results = [r for r in results if r.agent == agent]
        if topic:
            results = [r for r in results if r.topic == topic]
        if difficulty:
            results = [r for r in results if r.difficulty == difficulty]
        return results

    # ── Maintenance ────────────────────────────────────────────

    def clear(self) -> None:
        with self._lock:
            self._write_raw([])

    # ── Internal ───────────────────────────────────────────────

    def _read_raw(self) -> list[dict]:
        if not self._path.exists():
            return []
        try:
            with self._path.open(encoding="utf-8") as fh:
                data = json.load(fh)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _write_raw(self, data: list[dict]) -> None:
        with self._path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, default=str)


# ─────────────────────────────────────────────────────────────
# Serialisation helpers
# ─────────────────────────────────────────────────────────────

def _to_dict(r: ProblemResult) -> dict:
    return {
        "agent": r.agent,
        "problem_id": r.problem_id,
        "problem_title": r.problem_title,
        "topic": r.topic,
        "subtopic": r.subtopic,
        "difficulty": r.difficulty,
        "weight": r.weight,
        "tags": r.tags,
        "correctness": dataclasses.asdict(r.correctness),
        "runtime": dataclasses.asdict(r.runtime),
        "optimality": dataclasses.asdict(r.optimality),
        "quality": dataclasses.asdict(r.quality),
        "final_score": r.final_score,
        "evaluation_timestamp": r.evaluation_timestamp,
        "execution_duration_seconds": r.execution_duration_seconds,
    }


def _from_dict(d: dict) -> ProblemResult:
    return ProblemResult(
        agent=d["agent"],
        problem_id=d["problem_id"],
        problem_title=d["problem_title"],
        topic=d["topic"],
        subtopic=d.get("subtopic", ""),
        difficulty=d["difficulty"],
        weight=d.get("weight", 1.0),
        tags=d.get("tags", []),
        correctness=CorrectnessResult(**d["correctness"]),
        runtime=RuntimeResult(**d["runtime"]),
        optimality=OptimalityResult(**d["optimality"]),
        quality=QualityResult(**d["quality"]),
        final_score=d["final_score"],
        evaluation_timestamp=d["evaluation_timestamp"],
        execution_duration_seconds=d["execution_duration_seconds"],
    )
