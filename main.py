#!/usr/bin/env python3
"""
Coding Agent Evaluation Framework V2
=====================================
Main entry point — orchestrates the full evaluation pipeline.

Usage::

    # Evaluate all agents on all benchmarks
    python main.py

    # Evaluate specific agents
    python main.py --agents claude gemini

    # Evaluate a specific topic
    python main.py --topic dynamic_programming

    # Evaluate specific difficulty
    python main.py --difficulty Hard

    # Skip charts (faster)
    python main.py --no-charts

    # Use SQLite backend
    python main.py --storage sqlite

    # Custom report formats
    python main.py --formats terminal markdown

    # Dry-run (load benchmarks, validate, quit)
    python main.py --dry-run
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Force utf-8 encoding for stdout on Windows to prevent UnicodeEncodeError
if sys.stdout and getattr(sys.stdout, 'encoding', None) and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# ── ensure project root is on path ──────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    BENCHMARKS_DIR,
    AGENTS_DIR,
    DEFAULT_REPORT_FORMATS,
    DEFAULT_STORAGE_BACKEND,
    DEFAULT_WORKERS,
    REPORTS_DIR,
    CHARTS_DIR,
)
from core.loader import BenchmarkLoader
from core.scheduler import BenchmarkScheduler
from analytics.aggregator import ResultAggregator
from reports.report_manager import ReportManager
from leaderboards.leaderboard import LeaderboardGenerator
from visualization.charts import ChartGenerator
from storage.manager import StorageManager
from utils.logger import logger


# ─────────────────────────────────────────────────────────────────────────────


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="eval",
        description="Coding Agent Evaluation Framework V2",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "--agents", nargs="+", metavar="AGENT",
        help="Agent names to evaluate (default: auto-discover from agents/)",
    )
    p.add_argument(
        "--topic", metavar="TOPIC",
        help="Filter benchmarks by topic (e.g. dynamic_programming)",
    )
    p.add_argument(
        "--difficulty", choices=["Easy", "Medium", "Hard"],
        help="Filter benchmarks by difficulty",
    )
    p.add_argument(
        "--problem", metavar="ID",
        help="Run a single problem by its ID",
    )
    p.add_argument(
        "--workers", type=int, default=DEFAULT_WORKERS,
        help=f"Max parallel workers (default: {DEFAULT_WORKERS})",
    )
    p.add_argument(
        "--storage", choices=["json", "sqlite"], default=DEFAULT_STORAGE_BACKEND,
        help=f"Storage backend (default: {DEFAULT_STORAGE_BACKEND})",
    )
    p.add_argument(
        "--formats", nargs="+",
        choices=["terminal", "markdown", "json"],
        default=DEFAULT_REPORT_FORMATS,
        help="Report formats to generate",
    )
    p.add_argument(
        "--no-charts", action="store_true",
        help="Skip chart generation",
    )
    p.add_argument(
        "--no-leaderboard", action="store_true",
        help="Skip leaderboard output",
    )
    p.add_argument(
        "--dry-run", action="store_true",
        help="Load and validate benchmarks then exit without running",
    )
    p.add_argument(
        "--benchmarks-dir", type=Path, default=BENCHMARKS_DIR,
        help="Path to benchmarks directory",
    )
    p.add_argument(
        "--agents-dir", type=Path, default=AGENTS_DIR,
        help="Path to agents directory",
    )
    return p.parse_args()


# ─────────────────────────────────────────────────────────────────────────────


def discover_agents(agents_dir: Path, requested: list[str] | None) -> list[str]:
    """Return list of agent names to evaluate."""
    if requested:
        return requested
    if not agents_dir.exists():
        logger.error("Agents directory not found: %s", agents_dir)
        return []
    return sorted(p.name for p in agents_dir.iterdir() if p.is_dir())


def main() -> None:
    args = parse_args()

    # ── 1. Load benchmarks ───────────────────────────────────────────────────
    logger.info("═══════════════════════════════════════════════════")
    logger.info("  Coding Agent Evaluation Framework V2")
    logger.info("═══════════════════════════════════════════════════")
    loader = BenchmarkLoader(args.benchmarks_dir)
    all_benchmarks = loader.load_all(
        topics=[args.topic] if args.topic else None,
        difficulties=[args.difficulty] if args.difficulty else None,
        problem_ids=[args.problem] if args.problem else None,
    )

    if not all_benchmarks:
        logger.error("No benchmarks found. Check --benchmarks-dir or filters.")
        sys.exit(1)

    logger.info("Loaded %d benchmark(s).", len(all_benchmarks))

    if args.dry_run:
        logger.info("[DRY RUN] Benchmarks loaded and validated. Exiting.")
        for b in all_benchmarks:
            logger.info("  * %-30s  [%s]  %s", b.id, b.difficulty, b.topic)
        return

    # ── 2. Discover agents ───────────────────────────────────────────────────
    agents = discover_agents(args.agents_dir, args.agents)
    if not agents:
        logger.error("No agents found. Place solution files in agents/<name>/<problem_id>.py")
        sys.exit(1)
    logger.info("Evaluating agents: %s", ", ".join(agents))

    # ── 3. Run evaluation schedule ───────────────────────────────────────────
    scheduler = BenchmarkScheduler(
        benchmarks=all_benchmarks,
        agents=agents,
        agents_dir=args.agents_dir,
        max_workers=args.workers,
    )
    results, skipped_counts = scheduler.run()
    logger.info("Evaluation complete. %d result(s) collected.", len(results))

    if not results:
        logger.warning("No results to report.")
        return

    # ── 4. Save results ───────────────────────────────────────────────────────
    storage = StorageManager(backend=args.storage)
    storage.save_results(results)

    # ── 5. Aggregate into reports ─────────────────────────────────────────────
    aggregator = ResultAggregator(total_benchmarks=all_benchmarks)
    reports = aggregator.build_reports(results, skipped_counts)

    # ── 6. Generate reports ───────────────────────────────────────────────────
    report_manager = ReportManager(formats=args.formats)
    saved_paths = report_manager.generate_all(reports)
    logger.info("Reports written:")
    for agent, paths in saved_paths.items():
        for fmt, path in paths.items():
            logger.info("  [%s] %s → %s", agent, fmt, path)

    # ── 7. Leaderboards ───────────────────────────────────────────────────────
    if not args.no_leaderboard and len(reports) >= 1:
        lb = LeaderboardGenerator(reports)
        lb.print_all()
        lb_path = REPORTS_DIR / "leaderboard.md"
        lb.save_markdown(lb_path)
        logger.info("Leaderboard saved: %s", lb_path)

    # ── 8. Charts ─────────────────────────────────────────────────────────────
    if not args.no_charts:
        chart_gen = ChartGenerator(reports)
        chart_paths = chart_gen.generate_all()
        if chart_paths:
            logger.info("Charts generated (%d):", len(chart_paths))
            for name, path in chart_paths.items():
                logger.info("  %s → %s", name, path)

    logger.info("═══════════════════════════════════════════════════")
    logger.info("  All done! Results saved to: output/")
    logger.info("═══════════════════════════════════════════════════")


if __name__ == "__main__":
    main()
