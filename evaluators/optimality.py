"""
Optimality evaluator — uses a Gemini LLM to estimate the time/space
complexity of the agent's solution and compare it against the known optimal.

Scoring
───────
  Perfectly matches optimal time + space         → 100
  One complexity class worse (e.g. O(n log n) vs O(n)) → 70
  Two classes worse (e.g. O(n²) vs O(n))               → 40
  Extremely inefficient or wrong estimate               → 0–20

Fallback
────────
  If the API key is missing or the call fails, returns a neutral score
  of 50 with a note in the reasoning field.
"""

from __future__ import annotations

import os
import re

import google.generativeai as genai

from config.settings import LLM_MODEL
from core.models import OptimalityResult
from utils.logger import logger


# Configure once at import time — safe because load_dotenv() is called before
# any evaluator module is imported.
_api_key = os.environ.get("GEMINI_API_KEY", "")
if _api_key and _api_key != "your_api_key_here":
    genai.configure(api_key=_api_key)

_LLM_AVAILABLE = bool(_api_key and _api_key != "your_api_key_here")

_PROMPT_TEMPLATE = """
You are a code complexity analyser.

Analyse the following Python function and estimate its time and space complexity.
Then compare against the targets below.

TARGET time complexity:  {optimal_time}
TARGET space complexity: {optimal_space}

Code:
```python
{code}
```

Scoring instructions:
- If the code matches BOTH targets exactly → 100
- If time is one class worse (e.g. O(n log n) vs O(n)) → 70
- If time is two classes worse (e.g. O(n²) vs O(n)) → 40
- If time is extremely inefficient (e.g. O(2^n) vs O(n)) → 10-20
- Space mismatch alone deducts up to 10 points.

Reply with EXACTLY this format (no extra text):
SCORE: <integer 0-100>
TIME: <detected time complexity>
SPACE: <detected space complexity>
REASON: <one concise sentence>
""".strip()


def evaluate_optimality(
    agent_code_path: str,
    optimal_time: str,
    optimal_space: str,
) -> OptimalityResult:
    """
    Evaluate the algorithmic optimality of the solution at ``agent_code_path``.
    """
    try:
        with open(agent_code_path, encoding="utf-8") as fh:
            code = fh.read()
    except OSError as exc:
        logger.warning("Cannot read solution file for optimality: %s", exc)
        return _fallback(reason=f"Cannot read file: {exc}")

    if not _LLM_AVAILABLE:
        return _fallback(reason="GEMINI_API_KEY not configured.")

    try:
        model = genai.GenerativeModel(LLM_MODEL)
        prompt = _PROMPT_TEMPLATE.format(
            optimal_time=optimal_time,
            optimal_space=optimal_space,
            code=code,
        )
        response = model.generate_content(prompt)
        return _parse_response(response.text)
    except Exception as exc:
        logger.warning("LLM optimality evaluation failed: %s", exc)
        return _fallback(reason=f"LLM error: {exc}")


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def _parse_response(text: str) -> OptimalityResult:
    score = 50.0
    time_c = "Unknown"
    space_c = "Unknown"
    reason = "Could not parse LLM response."

    score_m = re.search(r"SCORE:\s*(\d+)", text)
    time_m  = re.search(r"TIME:\s*(.+)", text)
    space_m = re.search(r"SPACE:\s*(.+)", text)
    reason_m = re.search(r"REASON:\s*(.+)", text)

    if score_m:
        score = float(min(100, max(0, int(score_m.group(1)))))
    if time_m:
        time_c = time_m.group(1).strip()
    if space_m:
        space_c = space_m.group(1).strip()
    if reason_m:
        reason = reason_m.group(1).strip()

    return OptimalityResult(
        score=score,
        detected_time_complexity=time_c,
        detected_space_complexity=space_c,
        reasoning=reason,
    )


def _fallback(reason: str) -> OptimalityResult:
    return OptimalityResult(
        score=50.0,
        detected_time_complexity="Unknown",
        detected_space_complexity="Unknown",
        reasoning=reason,
    )
