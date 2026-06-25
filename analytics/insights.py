"""
Insight generator — derives human-readable strengths, weaknesses,
and recommendations from aggregated analytics data.
"""

from __future__ import annotations

from config.settings import STRENGTH_THRESHOLD, WEAKNESS_THRESHOLD


def compute_strengths(topic_scores: dict[str, float]) -> list[str]:
    """Topics where the agent scores above STRENGTH_THRESHOLD."""
    return [
        topic.replace("_", " ").title()
        for topic, score in sorted(topic_scores.items())
        if score >= STRENGTH_THRESHOLD
    ]


def compute_weaknesses(topic_scores: dict[str, float]) -> list[str]:
    """Topics where the agent scores below WEAKNESS_THRESHOLD."""
    return [
        topic.replace("_", " ").title()
        for topic, score in sorted(topic_scores.items())
        if score < WEAKNESS_THRESHOLD
    ]


def compute_recommendations(
    topic_scores: dict[str, float],
    difficulty_scores: dict[str, float],
    failure_distribution: dict[str, float],
    avg_quality: float,
    avg_optimality: float,
) -> list[str]:
    """
    Generate actionable recommendations based on observed analytics.
    """
    recs: list[str] = []

    # Weak topics
    weak_topics = [t for t, s in topic_scores.items() if s < WEAKNESS_THRESHOLD]
    if weak_topics:
        names = ", ".join(t.replace("_", " ").title() for t in weak_topics[:3])
        recs.append(f"Prioritise practice on: {names}.")

    # Hard problems
    hard_score = difficulty_scores.get("Hard", 100)
    if hard_score < 60:
        recs.append(
            f"Hard problem score ({hard_score:.1f}%) is low — "
            "focus on complex algorithm design and edge-case handling."
        )

    # Failure types
    if failure_distribution.get("timeout", 0) > 10:
        recs.append(
            "High timeout rate detected — review solutions for sub-optimal time complexity."
        )
    if failure_distribution.get("runtime_exception", 0) > 5:
        recs.append(
            "Runtime exceptions are frequent — improve input validation and error handling."
        )
    if failure_distribution.get("wrong_answer", 0) > 15:
        recs.append(
            "High wrong-answer rate — increase test coverage and review edge cases."
        )

    # Code quality
    if avg_quality < 70:
        recs.append(
            f"Code quality score ({avg_quality:.1f}%) is below average — "
            "improve naming, reduce complexity, and address lint warnings."
        )

    # Optimality
    if avg_optimality < 60:
        recs.append(
            f"Algorithmic optimality score ({avg_optimality:.1f}%) is low — "
            "work on identifying and applying optimal algorithms and data structures."
        )

    if not recs:
        recs.append("Performance is strong across all dimensions. Keep it up!")

    return recs
