"""
BenchmarkScheduler — generates and executes Agent × Problem evaluation jobs.

Responsibilities
────────────────
1. Build the cartesian product of (agents) × (benchmarks).
2. Skip agent/problem pairs where no solution file exists.
3. Execute all jobs concurrently using a ThreadPoolExecutor.
4. Report progress via a callback (used by the CLI progress bar).
5. Return a flat list of ProblemResult objects.
"""

from __future__ import annotations

import concurrent.futures
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from config.settings import AGENTS_DIR, DEFAULT_WORKERS, SCORE_WEIGHTS, SOLUTION_TIMEOUT_SECONDS
from core.loader import load_module_from_path
from core.models import (
    BenchmarkSpec,
    EvaluationJob,
    ProblemResult,
)
from core.runner import run_tests_sequentially, classify_failures, FAILURE_WRONG_ANSWER
from evaluators.correctness import evaluate_correctness
from evaluators.runtime import evaluate_runtime
from evaluators.optimality import evaluate_optimality
from evaluators.quality import evaluate_quality
from utils.logger import logger
from utils.timer import timed_block


# ─────────────────────────────────────────────────────────────
# Scheduler
# ─────────────────────────────────────────────────────────────

class BenchmarkScheduler:
    """
    Creates and executes (agent, problem) evaluation jobs.

    Usage::

        scheduler = BenchmarkScheduler(benchmarks, agents)
        results = scheduler.run(max_workers=4, progress_cb=my_cb)
    """

    def __init__(
        self,
        benchmarks: list[BenchmarkSpec],
        agents: list[str],
        agents_dir: Optional[Path] = None,
        max_workers: int = DEFAULT_WORKERS,
    ) -> None:
        self._benchmarks = benchmarks
        self._agents = agents
        self._agents_dir = Path(agents_dir) if agents_dir else AGENTS_DIR
        self._max_workers = max_workers

    # ── Public ────────────────────────────────────────────────

    def build_jobs(self) -> tuple[list[EvaluationJob], dict[str, int]]:
        """Return all (agent, benchmark) jobs that have a solution file, plus skipped counts."""
        jobs: list[EvaluationJob] = []
        skipped: dict[str, int] = {agent: 0 for agent in self._agents}
        for agent in self._agents:
            for benchmark in self._benchmarks:
                sol_path = self._agents_dir / agent / f"{benchmark.id}.py"
                if sol_path.exists():
                    jobs.append(EvaluationJob(
                        agent_name=agent,
                        benchmark=benchmark,
                        solution_path=str(sol_path),
                    ))
                else:
                    skipped[agent] = skipped.get(agent, 0) + 1
                    logger.debug(
                        "No solution for agent '%s' on problem '%s'. Skipping.",
                        agent, benchmark.id,
                    )
        return jobs, skipped

    def run(
        self,
        progress_cb: Optional[Callable[[int, int, str, str], None]] = None,
    ) -> tuple[list[ProblemResult], dict[str, int]]:
        """
        Execute all jobs concurrently.

        Returns
        ───────
        (results, skipped_counts):
          results       – list of ProblemResult objects
          skipped_counts – dict mapping agent_name → number of skipped problems

        progress_cb signature: (completed, total, agent, problem_id) → None
        """
        jobs, skipped_counts = self.build_jobs()
        total = len(jobs)
        completed_count = 0
        results: list[ProblemResult] = []

        logger.info(
            "Scheduler: %d job(s) across %d agent(s) and %d problem(s).",
            total, len(self._agents), len(self._benchmarks),
        )

        if total == 0:
            logger.warning("No evaluation jobs found. Check agent solution files.")
            return [], skipped_counts

        with concurrent.futures.ThreadPoolExecutor(max_workers=self._max_workers) as executor:
            future_map = {
                executor.submit(_evaluate_job, job): job
                for job in jobs
            }

            for future in concurrent.futures.as_completed(future_map):
                job = future_map[future]
                try:
                    result = future.result()
                    if result is not None:
                        results.append(result)
                except Exception as exc:
                    logger.error(
                        "Job failed [%s / %s]: %s",
                        job.agent_name, job.benchmark.id, exc,
                    )

                completed_count += 1
                if progress_cb:
                    try:
                        progress_cb(completed_count, total, job.agent_name, job.benchmark.id)
                    except Exception:
                        pass

        logger.info("Scheduler: completed %d/%d job(s).", len(results), total)
        return results, skipped_counts


# ─────────────────────────────────────────────────────────────
# Job execution  (runs in a thread-pool worker)
# ─────────────────────────────────────────────────────────────

def _evaluate_job(job: EvaluationJob) -> Optional[ProblemResult]:
    """
    Full evaluation pipeline for one (agent, problem) pair.

    Pipeline
    ────────
    Generate Tests → Run Reference → Run Agent →
    Correctness → Runtime → Optimality → Quality → ProblemResult
    """
    bench = job.benchmark
    agent = job.agent_name

    with timed_block(f"{agent}/{bench.id}") as timer:
        # ── Load modules ───────────────────────────────────────
        try:
            gen_mod = load_module_from_path(
                f"{bench.id}_gen_{agent}",
                str(Path(bench.benchmark_dir) / "generator.py"),
            )
            ref_mod = load_module_from_path(
                f"{bench.id}_ref_{agent}",
                str(Path(bench.benchmark_dir) / "reference.py"),
            )
            agent_mod = load_module_from_path(
                f"{bench.id}_{agent}",
                job.solution_path,
            )
        except ImportError as exc:
            logger.error("Import error [%s / %s]: %s", agent, bench.id, exc)
            return None

        # ── Generate tests ─────────────────────────────────────
        try:
            tests = gen_mod.generate_tests(bench.num_test_cases)
        except Exception as exc:
            logger.error("Generator error [%s]: %s", bench.id, exc)
            return None

        # ── Run reference and agent ────────────────────────────
        ref_results  = run_tests_sequentially(ref_mod.solve, tests, SOLUTION_TIMEOUT_SECONDS)
        agent_results = run_tests_sequentially(agent_mod.solve, tests, SOLUTION_TIMEOUT_SECONDS)

        # ── Evaluators ─────────────────────────────────────────
        corr   = evaluate_correctness(ref_results, agent_results)
        rt     = evaluate_runtime(ref_results, agent_results)
        opt    = evaluate_optimality(
            job.solution_path,
            bench.optimal_time,
            bench.optimal_space,
        )
        qual   = evaluate_quality(job.solution_path)

    # ── Composite score ────────────────────────────────────────
    w = SCORE_WEIGHTS
    final = (
        w["correctness"] * corr.score
        + w["optimality"]  * opt.score
        + w["runtime"]     * rt.score
        + w["quality"]     * qual.score
    )

    return ProblemResult(
        agent=agent,
        problem_id=bench.id,
        problem_title=bench.title,
        topic=bench.topic,
        subtopic=bench.subtopic,
        difficulty=bench.difficulty,
        weight=bench.weight,
        tags=bench.tags,
        correctness=corr,
        runtime=rt,
        optimality=opt,
        quality=qual,
        final_score=round(final, 2),
        evaluation_timestamp=datetime.now(timezone.utc).isoformat(),
        execution_duration_seconds=round(timer["elapsed_seconds"], 4),
    )
