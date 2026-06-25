"""
Quality evaluator — multi-signal code quality assessment.

Signals (out of 100 total)
──────────────────────────
  1. Cyclomatic complexity via Radon    (up to −30 penalty)
  2. Lint errors via Ruff               (up to −30 penalty)
  3. LLM qualitative review via Gemini  (0–40 bonus blended in)

The three signals are combined deterministically.  The LLM signal is
optional — if the API key is absent the score is computed from 1 & 2 only
and re-scaled to 0–100.
"""

from __future__ import annotations

import os
import re
import subprocess

import google.generativeai as genai
from radon.complexity import cc_visit

from config.settings import LLM_MODEL
from core.models import QualityResult
from utils.logger import logger


_api_key = os.environ.get("GEMINI_API_KEY", "")
_LLM_AVAILABLE = bool(_api_key and _api_key != "your_api_key_here")

_LLM_PROMPT = """
You are a senior software engineer reviewing competitive-programming Python code.

Code:
```python
{code}
```

Evaluate for: variable naming quality, code clarity, absence of magic numbers,
proper use of language features, and overall elegance.

Output ONLY a single integer between 0 and 40.
40 = exceptionally clean, readable, and idiomatic.
20 = functional but average quality.
0  = unreadable or extremely poor quality.
""".strip()


def evaluate_quality(agent_code_path: str) -> QualityResult:
    """
    Compute a composite code quality score for the solution at *agent_code_path*.
    """
    try:
        with open(agent_code_path, encoding="utf-8") as fh:
            code = fh.read()
    except OSError as exc:
        logger.warning("Cannot read solution for quality eval: %s", exc)
        return QualityResult(
            score=0.0, cyclomatic_complexity_score=0.0, lint_score=0.0,
            llm_score=0.0, lint_error_count=0, avg_cyclomatic_complexity=0.0,
        )

    base_score = 100.0

    # ── Signal 1: Radon cyclomatic complexity ──────────────────
    avg_cc = 0.0
    cc_penalty = 0.0
    try:
        blocks = cc_visit(code)
        if blocks:
            avg_cc = sum(b.complexity for b in blocks) / len(blocks)
            if avg_cc > 5:
                cc_penalty = min(30.0, (avg_cc - 5) * 5)
    except Exception as exc:
        logger.debug("Radon error: %s", exc)
    cc_score = 100.0 - cc_penalty

    # ── Signal 2: Ruff linting ─────────────────────────────────
    lint_error_count = 0
    lint_penalty = 0.0
    try:
        proc = subprocess.run(
            ["ruff", "check", "--output-format", "concise", agent_code_path],
            capture_output=True, text=True,
        )
        lint_error_count = proc.stdout.count("\n")
        lint_penalty = min(30.0, lint_error_count * 2)
    except FileNotFoundError:
        logger.debug("ruff not found — skipping lint signal.")
    except Exception as exc:
        logger.debug("Ruff error: %s", exc)
    lint_score = 100.0 - lint_penalty

    base_score -= cc_penalty + lint_penalty  # max possible now: 100

    # ── Signal 3: LLM qualitative review ──────────────────────
    llm_raw = 0.0
    if _LLM_AVAILABLE:
        try:
            genai.configure(api_key=_api_key)
            model = genai.GenerativeModel(LLM_MODEL)
            resp = model.generate_content(_LLM_PROMPT.format(code=code))
            m = re.search(r"\d+", resp.text)
            if m:
                llm_raw = float(min(40, max(0, int(m.group()))))
        except Exception as exc:
            logger.debug("LLM quality error: %s", exc)

    # Blend: 60% from static signals, 40% from LLM
    if _LLM_AVAILABLE:
        final_score = (base_score * 0.60) + llm_raw
    else:
        # Re-scale base_score (max 100 after penalties) to 0–100
        final_score = base_score

    return QualityResult(
        score=round(max(0.0, min(100.0, final_score)), 2),
        cyclomatic_complexity_score=round(cc_score, 2),
        lint_score=round(lint_score, 2),
        llm_score=round(llm_raw, 2),
        lint_error_count=lint_error_count,
        avg_cyclomatic_complexity=round(avg_cc, 2),
    )
