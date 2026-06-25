"""
Global configuration for the Coding Agent Evaluation Framework V2.
All paths, weights, limits, and model names live here so they can be
changed in one place without touching any other module.
"""

from pathlib import Path

# ─────────────────────────────────────────────
# Directory layout
# ─────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.parent
BENCHMARKS_DIR = BASE_DIR / "benchmarks"
AGENTS_DIR = BASE_DIR / "agents"
OUTPUT_DIR = BASE_DIR / "output"
REPORTS_DIR = OUTPUT_DIR / "reports"
CHARTS_DIR = OUTPUT_DIR / "charts"
LOGS_DIR = OUTPUT_DIR / "logs"
RESULTS_DB = OUTPUT_DIR / "results.db"
RESULTS_JSON = OUTPUT_DIR / "results.json"

# ─────────────────────────────────────────────
# Concurrency
# ─────────────────────────────────────────────
DEFAULT_WORKERS: int = 4
MAX_WORKERS: int = 16

# ─────────────────────────────────────────────
# Scoring weights  (must sum to 1.0)
# ─────────────────────────────────────────────
SCORE_WEIGHTS: dict[str, float] = {
    "correctness": 0.50,
    "optimality":  0.25,
    "runtime":     0.10,
    "quality":     0.15,
}

# ─────────────────────────────────────────────
# Execution limits
# ─────────────────────────────────────────────
SOLUTION_TIMEOUT_SECONDS: float = 10.0

# ─────────────────────────────────────────────
# LLM settings
# ─────────────────────────────────────────────
LLM_MODEL: str = "gemini-2.0-flash-exp"

# ─────────────────────────────────────────────
# Storage backend  ("json" | "sqlite")
# ─────────────────────────────────────────────
DEFAULT_STORAGE_BACKEND: str = "json"

# ─────────────────────────────────────────────
# Report formats
# ─────────────────────────────────────────────
DEFAULT_REPORT_FORMATS: list[str] = ["terminal", "markdown", "json"]

# ─────────────────────────────────────────────
# Analytics thresholds
# ─────────────────────────────────────────────
STRENGTH_THRESHOLD: float = 85.0   # topic score above this → strength
WEAKNESS_THRESHOLD: float = 65.0   # topic score below this → weakness
