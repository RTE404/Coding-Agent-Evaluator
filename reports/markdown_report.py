"""
Markdown report — GitHub-flavoured markdown with tables and emoji.
"""

from __future__ import annotations

from core.models import AgentReport
from reports.base import ReportGenerator


def _score_emoji(score: float) -> str:
    if score >= 85:
        return "🟢"
    if score >= 65:
        return "🟡"
    return "🔴"


def _bar(score: float, width: int = 20) -> str:
    filled = int(round(score / 100 * width))
    return "█" * filled + "░" * (width - filled)


class MarkdownReport(ReportGenerator):

    @property
    def extension(self) -> str:
        return "md"

    def generate(self, report: AgentReport) -> str:
        lines: list[str] = []
        agent = report.agent

        lines.append(f"# Benchmark Report — {agent}")
        lines.append("")
        lines.append(
            f"> Generated: {report.timestamp[:19].replace('T', ' ')} UTC  "
        )
        lines.append(f"> Problems Run: **{report.total_problems}**  ")
        lines.append(f"> Problems Skipped: **{report.problems_skipped}**")
        lines.append("")

        # ── Executive summary ─────────────────────────────────
        lines.append("## 📊 Executive Summary")
        lines.append("")
        oe = _score_emoji(report.overall_score)
        lines.append(f"| Metric | Score |")
        lines.append(f"|--------|-------|")
        lines.append(f"| {oe} Overall Score | **{report.overall_score:.1f} / 100** |")
        lines.append(f"| Correctness | {report.avg_correctness:.1f}% |")
        lines.append(f"| Optimality  | {report.avg_optimality:.1f}% |")
        lines.append(f"| Runtime     | {report.avg_runtime:.1f}% |")
        lines.append(f"| Quality     | {report.avg_quality:.1f}% |")
        lines.append("")

        # ── Topic performance ─────────────────────────────────
        lines.append("## 📚 Topic Performance")
        lines.append("")
        lines.append("| Topic | Score | Bar |")
        lines.append("|-------|-------|-----|")
        for topic, score in sorted(report.topic_scores.items(), key=lambda x: -x[1]):
            nice = topic.replace("_", " ").title()
            em = _score_emoji(score)
            bar = _bar(score, 16)
            lines.append(f"| {em} {nice} | {score:.1f}% | `{bar}` |")
        lines.append("")

        # ── Difficulty breakdown ──────────────────────────────
        lines.append("## 🎯 Difficulty Breakdown")
        lines.append("")
        lines.append("| Difficulty | Score | Bar |")
        lines.append("|------------|-------|-----|")
        for diff in ["Easy", "Medium", "Hard"]:
            score = report.difficulty_scores.get(diff, 0.0)
            em = _score_emoji(score)
            bar = _bar(score, 16)
            lines.append(f"| {em} {diff} | {score:.1f}% | `{bar}` |")
        lines.append("")

        # ── Failure analysis ──────────────────────────────────
        if report.failure_analysis:
            lines.append("## ❌ Failure Analysis")
            lines.append("")
            lines.append("| Failure Type | Percentage |")
            lines.append("|-------------|-----------|")
            for ftype, pct in report.failure_analysis.items():
                nice = ftype.replace("_", " ").title()
                lines.append(f"| {nice} | {pct:.1f}% |")
            lines.append("")

        # ── Performance stats ─────────────────────────────────
        ps = report.performance_stats
        if ps:
            lines.append("## 📈 Performance Statistics")
            lines.append("")
            lines.append(f"- **Best Problem:** {ps.get('best_problem','?')} ({ps.get('best_score',0):.1f}%)")
            lines.append(f"- **Worst Problem:** {ps.get('worst_problem','?')} ({ps.get('worst_score',0):.1f}%)")
            lines.append(f"- **Median Score:** {ps.get('median_score',0):.1f}%")
            lines.append(f"- **Consistency Score:** {ps.get('consistency_score',0):.1f}%")
            lines.append(f"- **Std Dev:** {ps.get('std_dev',0):.2f}")
            lines.append("")

        # ── Runtime stats ─────────────────────────────────────
        rs = report.runtime_stats
        if rs:
            lines.append("## ⚡ Runtime Statistics")
            lines.append("")
            lines.append(f"- **Average:** {rs.get('avg_ms',0):.3f} ms")
            lines.append(f"- **Fastest:** {rs.get('fastest_problem','?')} ({rs.get('min_ms',0):.3f} ms)")
            lines.append(f"- **Slowest:** {rs.get('slowest_problem','?')} ({rs.get('max_ms',0):.3f} ms)")
            lines.append(f"- **p95:** {rs.get('p95_ms',0):.3f} ms")
            lines.append("")

        # ── Strengths & weaknesses ────────────────────────────
        if report.strengths:
            lines.append("## ✅ Strengths")
            lines.append("")
            for s in report.strengths:
                lines.append(f"- {s}")
            lines.append("")

        if report.weaknesses:
            lines.append("## ⚠️ Weaknesses")
            lines.append("")
            for w in report.weaknesses:
                lines.append(f"- {w}")
            lines.append("")

        # ── Recommendations ───────────────────────────────────
        if report.recommendations:
            lines.append("## 💡 Recommendations")
            lines.append("")
            for i, rec in enumerate(report.recommendations, 1):
                lines.append(f"{i}. {rec}")
            lines.append("")

        # ── Problem-wise table ────────────────────────────────
        lines.append("## 📋 Problem-wise Results")
        lines.append("")
        lines.append("| Problem | Topic | Difficulty | Correct | Runtime | Optimal | Quality | Final |")
        lines.append("|---------|-------|-----------|---------|---------|---------|---------|-------|")
        for r in sorted(report.results, key=lambda x: -x.final_score):
            em = _score_emoji(r.final_score)
            topic_nice = r.topic.replace("_", " ").title()
            lines.append(
                f"| {em} {r.problem_title} | {topic_nice} | {r.difficulty} "
                f"| {r.correctness.score:.0f}% "
                f"| {r.runtime.score:.0f}% "
                f"| {r.optimality.score:.0f}% "
                f"| {r.quality.score:.0f}% "
                f"| **{r.final_score:.1f}** |"
            )
        lines.append("")
        lines.append("---")
        lines.append(f"*Report generated by Coding Agent Evaluation Framework V2*")
        lines.append("")

        return "\n".join(lines)
