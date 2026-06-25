"""
Terminal report — rich, colour-coded output using colorama + box-drawing
Unicode characters.  Rendered directly to stdout.
"""

from __future__ import annotations

import os
import shutil

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    _COLOR = True
except ImportError:
    _COLOR = False

from core.models import AgentReport
from reports.base import ReportGenerator


# ─── colour helpers ───────────────────────────────────────────────────────────

def _c(text: str, color: str) -> str:
    if not _COLOR:
        return text
    return color + text + Style.RESET_ALL


def _score_color(score: float) -> str:
    if not _COLOR:
        return ""
    if score >= 85:
        return Fore.GREEN
    if score >= 65:
        return Fore.YELLOW
    return Fore.RED


def _bar(score: float, width: int = 20) -> str:
    filled = int(round(score / 100 * width))
    filled = max(0, min(width, filled))
    bar = "█" * filled + "░" * (width - filled)
    if _COLOR:
        color = _score_color(score)
        return color + bar + Style.RESET_ALL
    return bar


# ─── report ───────────────────────────────────────────────────────────────────

class TerminalReport(ReportGenerator):

    @property
    def extension(self) -> str:
        return "txt"

    def generate(self, report: AgentReport) -> str:
        lines: list[str] = []
        width = min(shutil.get_terminal_size((80, 24)).columns, 80)
        div = "─" * width

        def h1(text: str) -> None:
            lines.append("")
            lines.append(_c("╔" + "═" * (width - 2) + "╗", Fore.CYAN if _COLOR else ""))
            title = f"  {text}  ".center(width - 2)
            lines.append(_c("║", Fore.CYAN if _COLOR else "") + title + _c("║", Fore.CYAN if _COLOR else ""))
            lines.append(_c("╚" + "═" * (width - 2) + "╝", Fore.CYAN if _COLOR else ""))

        def h2(text: str) -> None:
            lines.append("")
            lines.append(_c(f"  📊 {text}", Fore.CYAN if _COLOR else ""))
            lines.append("  " + div)

        def row(label: str, value: str, score: float = -1) -> None:
            label_s = f"  {label:<26}"
            if score >= 0:
                col = _score_color(score)
                val_s = _c(f"{value}", col)
            else:
                val_s = value
            lines.append(label_s + val_s)

        agent = report.agent.upper()
        h1(f"BENCHMARK REPORT  —  {agent}")

        # ── Executive summary ─────────────────────────────────
        h2("EXECUTIVE SUMMARY")
        row("Agent:",          report.agent)
        row("Problems Run:",   str(report.total_problems))
        row("Problems Skipped:", str(report.problems_skipped))
        row("Generated:",      report.timestamp[:19].replace("T", " ") + " UTC")
        row("Overall Score:", f"{report.overall_score:.1f} / 100", report.overall_score)

        # ── Overall metrics ───────────────────────────────────
        h2("OVERALL METRICS")
        metrics = [
            ("Correctness",  report.avg_correctness),
            ("Optimality",   report.avg_optimality),
            ("Runtime",      report.avg_runtime),
            ("Quality",      report.avg_quality),
        ]
        for label, score in metrics:
            bar = _bar(score)
            pct = _c(f"{score:.1f}%", _score_color(score))
            lines.append(f"  {label:<14} {bar}  {pct}")

        # ── Topic performance ─────────────────────────────────
        h2("TOPIC PERFORMANCE")
        for topic, score in sorted(report.topic_scores.items(), key=lambda x: -x[1]):
            nice = topic.replace("_", " ").title()
            bar = _bar(score, 16)
            pct = _c(f"{score:.1f}%", _score_color(score))
            lines.append(f"  {nice:<26} {bar}  {pct}")

        # ── Difficulty breakdown ──────────────────────────────
        h2("DIFFICULTY BREAKDOWN")
        for diff in ["Easy", "Medium", "Hard"]:
            score = report.difficulty_scores.get(diff, 0.0)
            bar = _bar(score, 16)
            pct = _c(f"{score:.1f}%", _score_color(score))
            lines.append(f"  {diff:<26} {bar}  {pct}")

        # ── Failure analysis ──────────────────────────────────
        if report.failure_analysis:
            h2("FAILURE ANALYSIS")
            for ftype, pct in report.failure_analysis.items():
                nice = ftype.replace("_", " ").title()
                lines.append(f"  {nice:<26} {pct:.1f}%")

        # ── Performance stats ─────────────────────────────────
        h2("PERFORMANCE STATISTICS")
        ps = report.performance_stats
        if ps:
            row("Best Problem:",   f"{ps.get('best_problem','?')} ({ps.get('best_score',0):.1f}%)")
            row("Worst Problem:",  f"{ps.get('worst_problem','?')} ({ps.get('worst_score',0):.1f}%)")
            row("Median Score:",   f"{ps.get('median_score',0):.1f}%")
            row("Consistency:",    f"{ps.get('consistency_score',0):.1f}%", ps.get("consistency_score", 0))

        # ── Runtime stats ─────────────────────────────────────
        h2("RUNTIME STATISTICS")
        rs = report.runtime_stats
        if rs:
            row("Avg Runtime:",    f"{rs.get('avg_ms',0):.3f} ms")
            row("Fastest:",        f"{rs.get('fastest_problem','?')} ({rs.get('min_ms',0):.3f} ms)")
            row("Slowest:",        f"{rs.get('slowest_problem','?')} ({rs.get('max_ms',0):.3f} ms)")
            row("p95 Runtime:",    f"{rs.get('p95_ms',0):.3f} ms")

        # ── Strengths & weaknesses ────────────────────────────
        if report.strengths:
            h2("STRENGTHS")
            for s in report.strengths:
                lines.append(f"  ✓  {s}")

        if report.weaknesses:
            h2("WEAKNESSES")
            for w in report.weaknesses:
                lines.append(f"  ✗  {w}")

        # ── Recommendations ───────────────────────────────────
        if report.recommendations:
            h2("RECOMMENDATIONS")
            for i, rec in enumerate(report.recommendations, 1):
                lines.append(f"  {i}. {rec}")

        # ── Problem-wise table ────────────────────────────────
        h2("PROBLEM-WISE RESULTS")
        header = f"  {'Problem':<30} {'Topic':<22} {'Diff':<8} {'Final':>6}"
        lines.append(_c(header, Fore.WHITE if _COLOR else ""))
        lines.append("  " + div)
        for r in sorted(report.results, key=lambda x: -x.final_score):
            col = _score_color(r.final_score)
            fs = _c(f"{r.final_score:>6.1f}", col)
            lines.append(
                f"  {r.problem_title:<30} "
                f"{r.topic.replace('_',' ').title():<22} "
                f"{r.difficulty:<8} "
                f"{fs}"
            )

        lines.append("")
        lines.append(_c("═" * width, Fore.CYAN if _COLOR else ""))
        lines.append("")
        return "\n".join(lines)
