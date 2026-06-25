"""
LeaderboardGenerator — produces multiple ranked leaderboards from
a dict of AgentReports.

Leaderboards generated
───────────────────────
  • Overall
  • Per topic  (arrays, strings, hashing, trees, graphs, dp, greedy, …)
  • Per difficulty  (Easy / Medium / Hard)
  • Correctness
  • Optimality
  • Runtime
  • Quality
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    _COLOR = True
except ImportError:
    _COLOR = False

from core.models import AgentReport
from utils.logger import logger


class LeaderboardGenerator:
    """
    Generates and renders all leaderboards.

    Usage::

        lb = LeaderboardGenerator(reports)
        lb.print_all()
        lb.save_markdown(path)
    """

    def __init__(self, reports: dict[str, AgentReport]) -> None:
        self._reports = reports
        self._agents  = list(reports.keys())

    # ── Public: render ─────────────────────────────────────────

    def print_all(self) -> None:
        """Print every leaderboard to stdout."""
        text = self.to_terminal()
        print(text)

    def to_terminal(self) -> str:
        sections: list[str] = []
        sections.append(self._render_board("🏆 OVERALL LEADERBOARD", self._overall()))
        sections.append(self._render_board("✅ CORRECTNESS LEADERBOARD", self._by_metric("avg_correctness")))
        sections.append(self._render_board("⚡ RUNTIME LEADERBOARD", self._by_metric("avg_runtime")))
        sections.append(self._render_board("🧠 OPTIMALITY LEADERBOARD", self._by_metric("avg_optimality")))
        sections.append(self._render_board("💎 QUALITY LEADERBOARD", self._by_metric("avg_quality")))

        # Topic leaderboards
        all_topics = self._all_topics()
        for topic in sorted(all_topics):
            nice = topic.replace("_", " ").title()
            sections.append(self._render_board(f"📚 {nice.upper()} LEADERBOARD", self._by_topic(topic)))

        # Difficulty leaderboards
        for diff in ["Easy", "Medium", "Hard"]:
            sections.append(self._render_board(f"🎯 {diff.upper()} PROBLEMS LEADERBOARD", self._by_difficulty(diff)))

        return "\n".join(sections)

    def to_markdown(self) -> str:
        lines: list[str] = ["# Leaderboards", ""]
        boards = [
            ("Overall",     self._overall()),
            ("Correctness", self._by_metric("avg_correctness")),
            ("Runtime",     self._by_metric("avg_runtime")),
            ("Optimality",  self._by_metric("avg_optimality")),
            ("Quality",     self._by_metric("avg_quality")),
        ]
        for name, board in boards:
            lines.append(f"## {name}")
            lines.append("")
            lines.append("| Rank | Agent | Score |")
            lines.append("|------|-------|-------|")
            for rank, (agent, score) in enumerate(board, 1):
                medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"{rank}.")
                lines.append(f"| {medal} | {agent} | {score:.1f}% |")
            lines.append("")

        all_topics = self._all_topics()
        if all_topics:
            lines.append("## Topic Leaderboards")
            lines.append("")
            for topic in sorted(all_topics):
                nice = topic.replace("_", " ").title()
                board = self._by_topic(topic)
                if not board:
                    continue
                lines.append(f"### {nice}")
                lines.append("")
                lines.append("| Rank | Agent | Score |")
                lines.append("|------|-------|-------|")
                for rank, (agent, score) in enumerate(board, 1):
                    medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"{rank}.")
                    lines.append(f"| {medal} | {agent} | {score:.1f}% |")
                lines.append("")

        return "\n".join(lines)

    def to_json(self) -> dict:
        data: dict = {
            "overall":     self._overall(),
            "correctness": self._by_metric("avg_correctness"),
            "runtime":     self._by_metric("avg_runtime"),
            "optimality":  self._by_metric("avg_optimality"),
            "quality":     self._by_metric("avg_quality"),
            "topics":      {},
            "difficulties": {},
        }
        for topic in self._all_topics():
            data["topics"][topic] = self._by_topic(topic)
        for diff in ["Easy", "Medium", "Hard"]:
            data["difficulties"][diff] = self._by_difficulty(diff)
        return data

    def save_markdown(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_markdown(), encoding="utf-8")
        logger.info("Leaderboard saved: %s", path)

    # ── Private: data builders ─────────────────────────────────

    def _overall(self) -> list[tuple[str, float]]:
        return _rank(self._agents, lambda a: self._reports[a].overall_score)

    def _by_metric(self, attr: str) -> list[tuple[str, float]]:
        return _rank(self._agents, lambda a: getattr(self._reports[a], attr, 0.0))

    def _by_topic(self, topic: str) -> list[tuple[str, float]]:
        def score_fn(a: str) -> float:
            return self._reports[a].topic_scores.get(topic, 0.0)
        return _rank(self._agents, score_fn)

    def _by_difficulty(self, diff: str) -> list[tuple[str, float]]:
        def score_fn(a: str) -> float:
            return self._reports[a].difficulty_scores.get(diff, 0.0)
        return _rank(self._agents, score_fn)

    def _all_topics(self) -> set[str]:
        topics: set[str] = set()
        for r in self._reports.values():
            topics.update(r.topic_scores.keys())
        return topics

    # ── Private: rendering ─────────────────────────────────────

    @staticmethod
    def _render_board(title: str, board: list[tuple[str, float]]) -> str:
        lines = ["", f"  {title}", "  " + "─" * 40]
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        for rank, (agent, score) in enumerate(board, 1):
            medal = medals.get(rank, f"  {rank}.")
            if _COLOR:
                col = Fore.YELLOW if rank == 1 else (Fore.WHITE if rank == 2 else Fore.CYAN)
                lines.append(f"  {medal}  {col}{agent:<20}{Style.RESET_ALL}  {score:.1f}%")
            else:
                lines.append(f"  {medal}  {agent:<20}  {score:.1f}%")
        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────

def _rank(agents: list[str], score_fn) -> list[tuple[str, float]]:
    return sorted(
        [(a, round(score_fn(a), 2)) for a in agents],
        key=lambda x: -x[1],
    )
