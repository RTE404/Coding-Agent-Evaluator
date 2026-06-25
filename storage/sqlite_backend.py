"""
SQLite storage backend — persists results to a local SQLite database.

Schema
──────
A single ``results`` table stores all fields from ProblemResult.
Nested dataclasses (correctness, runtime, optimality, quality) are
flattened into individual columns.

Thread-safety
─────────────
SQLite in WAL mode + check_same_thread=False + a threading.Lock
for writes makes this safe across the thread-pool workers.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Optional

from config.settings import RESULTS_DB
from core.models import (
    CorrectnessResult,
    OptimalityResult,
    ProblemResult,
    QualityResult,
    RuntimeResult,
)
from storage.base import StorageBackend
from utils.logger import logger

_CREATE_SQL = """
CREATE TABLE IF NOT EXISTS results (
    id                          INTEGER PRIMARY KEY AUTOINCREMENT,
    agent                       TEXT NOT NULL,
    problem_id                  TEXT NOT NULL,
    problem_title               TEXT NOT NULL,
    topic                       TEXT NOT NULL,
    subtopic                    TEXT,
    difficulty                  TEXT NOT NULL,
    weight                      REAL DEFAULT 1.0,
    tags                        TEXT,
    -- correctness
    corr_score                  REAL,
    corr_passed                 INTEGER,
    corr_total                  INTEGER,
    corr_failures               TEXT,
    -- runtime
    rt_score                    REAL,
    rt_agent_avg_ms             REAL,
    rt_ref_avg_ms               REAL,
    rt_ratio                    REAL,
    rt_agent_total_ms           REAL,
    rt_ref_total_ms             REAL,
    -- optimality
    opt_score                   REAL,
    opt_time                    TEXT,
    opt_space                   TEXT,
    opt_reasoning               TEXT,
    -- quality
    qual_score                  REAL,
    qual_cc_score               REAL,
    qual_lint_score             REAL,
    qual_llm_score              REAL,
    qual_lint_errors            INTEGER,
    qual_avg_cc                 REAL,
    -- composite
    final_score                 REAL,
    evaluation_timestamp        TEXT,
    execution_duration_seconds  REAL
);
"""

_INSERT_SQL = """
INSERT INTO results (
    agent, problem_id, problem_title, topic, subtopic, difficulty, weight, tags,
    corr_score, corr_passed, corr_total, corr_failures,
    rt_score, rt_agent_avg_ms, rt_ref_avg_ms, rt_ratio, rt_agent_total_ms, rt_ref_total_ms,
    opt_score, opt_time, opt_space, opt_reasoning,
    qual_score, qual_cc_score, qual_lint_score, qual_llm_score, qual_lint_errors, qual_avg_cc,
    final_score, evaluation_timestamp, execution_duration_seconds
) VALUES (
    ?,?,?,?,?,?,?,?,
    ?,?,?,?,
    ?,?,?,?,?,?,
    ?,?,?,?,
    ?,?,?,?,?,?,
    ?,?,?
);
"""


class SqliteBackend(StorageBackend):
    """SQLite storage backend with WAL mode for concurrent read access."""

    def __init__(self, path: Optional[Path] = None) -> None:
        self._path = Path(path) if path else RESULTS_DB
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._get_conn() as conn:
            conn.execute(_CREATE_SQL)

    # ── Write ──────────────────────────────────────────────────

    def save_result(self, result: ProblemResult) -> None:
        self.save_results([result])

    def save_results(self, results: list[ProblemResult]) -> None:
        rows = [_to_row(r) for r in results]
        with self._lock:
            with self._get_conn() as conn:
                conn.executemany(_INSERT_SQL, rows)
        logger.debug("Saved %d result(s) to SQLite.", len(results))

    # ── Read ───────────────────────────────────────────────────

    def load_results(
        self,
        agent: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
    ) -> list[ProblemResult]:
        clauses: list[str] = []
        params: list[str] = []

        if agent:
            clauses.append("agent = ?")
            params.append(agent)
        if topic:
            clauses.append("topic = ?")
            params.append(topic)
        if difficulty:
            clauses.append("difficulty = ?")
            params.append(difficulty)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM results {where} ORDER BY id;"

        with self._get_conn() as conn:
            rows = conn.execute(sql, params).fetchall()

        return [_from_row(row) for row in rows]

    # ── Maintenance ────────────────────────────────────────────

    def clear(self) -> None:
        with self._lock:
            with self._get_conn() as conn:
                conn.execute("DELETE FROM results;")


# ─────────────────────────────────────────────────────────────
# Row helpers
# ─────────────────────────────────────────────────────────────

def _to_row(r: ProblemResult) -> tuple:
    return (
        r.agent, r.problem_id, r.problem_title,
        r.topic, r.subtopic, r.difficulty,
        r.weight, json.dumps(r.tags),
        r.correctness.score, r.correctness.passed, r.correctness.total,
        json.dumps(r.correctness.failure_breakdown),
        r.runtime.score, r.runtime.agent_avg_ms, r.runtime.ref_avg_ms,
        r.runtime.ratio, r.runtime.agent_total_ms, r.runtime.ref_total_ms,
        r.optimality.score, r.optimality.detected_time_complexity,
        r.optimality.detected_space_complexity, r.optimality.reasoning,
        r.quality.score, r.quality.cyclomatic_complexity_score,
        r.quality.lint_score, r.quality.llm_score,
        r.quality.lint_error_count, r.quality.avg_cyclomatic_complexity,
        r.final_score, r.evaluation_timestamp, r.execution_duration_seconds,
    )


def _from_row(row: sqlite3.Row) -> ProblemResult:
    return ProblemResult(
        agent=row["agent"],
        problem_id=row["problem_id"],
        problem_title=row["problem_title"],
        topic=row["topic"],
        subtopic=row["subtopic"] or "",
        difficulty=row["difficulty"],
        weight=row["weight"],
        tags=json.loads(row["tags"] or "[]"),
        correctness=CorrectnessResult(
            score=row["corr_score"],
            passed=row["corr_passed"],
            total=row["corr_total"],
            failure_breakdown=json.loads(row["corr_failures"] or "{}"),
        ),
        runtime=RuntimeResult(
            score=row["rt_score"],
            agent_avg_ms=row["rt_agent_avg_ms"],
            ref_avg_ms=row["rt_ref_avg_ms"],
            ratio=row["rt_ratio"],
            agent_total_ms=row["rt_agent_total_ms"],
            ref_total_ms=row["rt_ref_total_ms"],
        ),
        optimality=OptimalityResult(
            score=row["opt_score"],
            detected_time_complexity=row["opt_time"],
            detected_space_complexity=row["opt_space"],
            reasoning=row["opt_reasoning"],
        ),
        quality=QualityResult(
            score=row["qual_score"],
            cyclomatic_complexity_score=row["qual_cc_score"],
            lint_score=row["qual_lint_score"],
            llm_score=row["qual_llm_score"],
            lint_error_count=row["qual_lint_errors"],
            avg_cyclomatic_complexity=row["qual_avg_cc"],
        ),
        final_score=row["final_score"],
        evaluation_timestamp=row["evaluation_timestamp"],
        execution_duration_seconds=row["execution_duration_seconds"],
    )
