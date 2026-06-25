"""
Visual analytics — generates and saves matplotlib charts.

Charts
───────
  1. radar_chart          — per-agent topic scores (spider chart)
  2. topic_bar_chart      — all agents × topics (grouped bar)
  3. difficulty_bar_chart — all agents × difficulties (grouped bar)
  4. score_distribution   — histogram of per-problem final scores
  5. runtime_histogram    — histogram of agent avg runtime (ms)
  6. overall_comparison   — horizontal bar chart of overall scores

All charts are saved as PNG to output/charts/<timestamp>/.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

try:
    import matplotlib
    matplotlib.use("Agg")   # non-interactive backend for server/CI use
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    _MPL_AVAILABLE = True
except ImportError:
    _MPL_AVAILABLE = False

from config.settings import CHARTS_DIR
from core.models import AgentReport
from utils.logger import logger


# ── Colour palette ──────────────────────────────────────────────
_PALETTE = [
    "#4FC3F7",  # light blue
    "#81C784",  # green
    "#FFB74D",  # orange
    "#F48FB1",  # pink
    "#CE93D8",  # purple
    "#80DEEA",  # cyan
]

_BG   = "#1A1A2E"
_GRID = "#2D2D4E"
_TEXT = "#E0E0E0"


def _style() -> None:
    plt.rcParams.update({
        "figure.facecolor":   _BG,
        "axes.facecolor":     _BG,
        "axes.edgecolor":     _GRID,
        "axes.labelcolor":    _TEXT,
        "axes.titlecolor":    _TEXT,
        "xtick.color":        _TEXT,
        "ytick.color":        _TEXT,
        "grid.color":         _GRID,
        "text.color":         _TEXT,
        "legend.facecolor":   _BG,
        "legend.edgecolor":   _GRID,
        "font.family":        "DejaVu Sans",
        "font.size":          10,
    })


class ChartGenerator:
    """
    Generates and saves all visual analytics charts.

    Usage::

        gen = ChartGenerator(reports)
        paths = gen.generate_all()
    """

    def __init__(
        self,
        reports: dict[str, AgentReport],
        output_dir: Optional[Path] = None,
    ) -> None:
        self._reports = reports
        self._agents  = list(reports.keys())
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        self._dir = (Path(output_dir) if output_dir else CHARTS_DIR) / timestamp
        self._dir.mkdir(parents=True, exist_ok=True)

    def generate_all(self) -> dict[str, Path]:
        """Generate all charts and return {chart_name → file_path}."""
        if not _MPL_AVAILABLE:
            logger.warning("matplotlib/numpy not installed — skipping charts.")
            return {}

        _style()
        saved: dict[str, Path] = {}

        generators = [
            ("overall_comparison",   self._overall_comparison),
            ("topic_bar_chart",      self._topic_bar_chart),
            ("difficulty_bar_chart", self._difficulty_bar_chart),
            ("score_distribution",   self._score_distribution),
            ("runtime_histogram",    self._runtime_histogram),
        ]

        # Radar chart — one per agent
        for agent in self._agents:
            name = f"radar_{agent}"
            path = self._radar_chart(agent)
            if path:
                saved[name] = path

        for name, fn in generators:
            try:
                path = fn()
                if path:
                    saved[name] = path
            except Exception as exc:
                logger.warning("Chart '%s' failed: %s", name, exc)

        logger.info("Generated %d chart(s) in %s", len(saved), self._dir)
        return saved

    # ── 1. Radar (spider) chart ───────────────────────────────

    def _radar_chart(self, agent: str) -> Optional[Path]:
        report = self._reports[agent]
        topics = sorted(report.topic_scores.keys())
        if not topics:
            return None

        n = len(topics)
        angles = [2 * math.pi * i / n for i in range(n)] + [0]
        scores = [report.topic_scores[t] for t in topics] + [report.topic_scores[topics[0]]]

        fig, ax = plt.subplots(figsize=(7, 7), subplot_kw={"polar": True})
        fig.patch.set_facecolor(_BG)
        ax.set_facecolor(_BG)
        ax.plot(angles, scores, color=_PALETTE[0], linewidth=2)
        ax.fill(angles, scores, color=_PALETTE[0], alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([t.replace("_", "\n").title() for t in topics], size=8, color=_TEXT)
        ax.set_ylim(0, 100)
        ax.set_yticks([20, 40, 60, 80, 100])
        ax.set_yticklabels(["20", "40", "60", "80", "100"], size=7, color=_TEXT)
        ax.grid(color=_GRID, linestyle="--", linewidth=0.5)
        ax.set_title(f"{agent} — Topic Radar", color=_TEXT, size=13, pad=20)

        path = self._dir / f"radar_{agent}.png"
        fig.savefig(path, bbox_inches="tight", facecolor=_BG, dpi=120)
        plt.close(fig)
        return path

    # ── 2. Topic grouped bar chart ────────────────────────────

    def _topic_bar_chart(self) -> Optional[Path]:
        all_topics = sorted({
            t for r in self._reports.values() for t in r.topic_scores
        })
        if not all_topics or not self._agents:
            return None

        n_topics = len(all_topics)
        n_agents = len(self._agents)
        x = np.arange(n_topics)
        width = 0.8 / n_agents

        fig, ax = plt.subplots(figsize=(max(12, n_topics * 1.5), 6))
        for i, agent in enumerate(self._agents):
            scores = [self._reports[agent].topic_scores.get(t, 0) for t in all_topics]
            bars = ax.bar(x + i * width, scores, width, label=agent, color=_PALETTE[i % len(_PALETTE)], alpha=0.85)

        ax.set_xlabel("Topic", labelpad=8)
        ax.set_ylabel("Score (%)")
        ax.set_title("Topic Performance — All Agents", size=13)
        ax.set_xticks(x + width * (n_agents - 1) / 2)
        ax.set_xticklabels([t.replace("_", "\n").title() for t in all_topics], rotation=15, ha="right", size=8)
        ax.set_ylim(0, 110)
        ax.axhline(y=100, color=_GRID, linestyle="--", linewidth=0.5)
        ax.legend(loc="upper right")
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        path = self._dir / "topic_bar_chart.png"
        fig.savefig(path, bbox_inches="tight", facecolor=_BG, dpi=120)
        plt.close(fig)
        return path

    # ── 3. Difficulty grouped bar chart ──────────────────────

    def _difficulty_bar_chart(self) -> Optional[Path]:
        diffs = ["Easy", "Medium", "Hard"]
        n_agents = len(self._agents)
        x = np.arange(len(diffs))
        width = 0.8 / n_agents

        fig, ax = plt.subplots(figsize=(8, 5))
        for i, agent in enumerate(self._agents):
            scores = [self._reports[agent].difficulty_scores.get(d, 0) for d in diffs]
            ax.bar(x + i * width, scores, width, label=agent, color=_PALETTE[i % len(_PALETTE)], alpha=0.85)

        ax.set_xlabel("Difficulty")
        ax.set_ylabel("Score (%)")
        ax.set_title("Difficulty Breakdown — All Agents", size=13)
        ax.set_xticks(x + width * (n_agents - 1) / 2)
        ax.set_xticklabels(diffs)
        ax.set_ylim(0, 110)
        ax.axhline(y=100, color=_GRID, linestyle="--", linewidth=0.5)
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        path = self._dir / "difficulty_bar_chart.png"
        fig.savefig(path, bbox_inches="tight", facecolor=_BG, dpi=120)
        plt.close(fig)
        return path

    # ── 4. Score distribution histogram ──────────────────────

    def _score_distribution(self) -> Optional[Path]:
        fig, ax = plt.subplots(figsize=(9, 5))
        for i, agent in enumerate(self._agents):
            scores = [r.final_score for r in self._reports[agent].results]
            if scores:
                ax.hist(scores, bins=15, alpha=0.6, label=agent, color=_PALETTE[i % len(_PALETTE)])

        ax.set_xlabel("Final Score (%)")
        ax.set_ylabel("Number of Problems")
        ax.set_title("Score Distribution — All Agents", size=13)
        ax.set_xlim(0, 100)
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        path = self._dir / "score_distribution.png"
        fig.savefig(path, bbox_inches="tight", facecolor=_BG, dpi=120)
        plt.close(fig)
        return path

    # ── 5. Runtime histogram ──────────────────────────────────

    def _runtime_histogram(self) -> Optional[Path]:
        fig, ax = plt.subplots(figsize=(9, 5))
        for i, agent in enumerate(self._agents):
            times = [r.runtime.agent_avg_ms for r in self._reports[agent].results]
            if times:
                ax.hist(times, bins=15, alpha=0.6, label=agent, color=_PALETTE[i % len(_PALETTE)])

        ax.set_xlabel("Avg Runtime per Problem (ms)")
        ax.set_ylabel("Number of Problems")
        ax.set_title("Runtime Distribution — All Agents", size=13)
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        path = self._dir / "runtime_histogram.png"
        fig.savefig(path, bbox_inches="tight", facecolor=_BG, dpi=120)
        plt.close(fig)
        return path

    # ── 6. Overall comparison (horizontal bar) ────────────────

    def _overall_comparison(self) -> Optional[Path]:
        ranked = sorted(self._agents, key=lambda a: self._reports[a].overall_score, reverse=True)
        scores = [self._reports[a].overall_score for a in ranked]

        fig, ax = plt.subplots(figsize=(8, max(3, len(ranked))))
        bars = ax.barh(ranked[::-1], scores[::-1],
                       color=[_PALETTE[i % len(_PALETTE)] for i in range(len(ranked))],
                       alpha=0.85)

        ax.set_xlabel("Overall Score (%)")
        ax.set_title("Overall Agent Comparison", size=13)
        ax.set_xlim(0, 105)

        for bar, score in zip(bars, scores[::-1]):
            ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                    f"{score:.1f}%", va="center", color=_TEXT, size=9)

        ax.grid(axis="x", linestyle="--", alpha=0.4)

        path = self._dir / "overall_comparison.png"
        fig.savefig(path, bbox_inches="tight", facecolor=_BG, dpi=120)
        plt.close(fig)
        return path
