"""
BenchmarkLoader — recursive discovery and validation of benchmark problems.

Discovery rules
───────────────
1. Walk every subdirectory of BENCHMARKS_DIR.
2. Any directory containing a ``problem.json`` is treated as a problem.
3. ``problem.json`` must pass JSON-Schema validation (config/schema.json).
4. The directory must also contain ``reference.py`` and ``generator.py``.
5. Duplicate IDs across problems raise a non-fatal warning (first wins).
6. Invalid problems are skipped and logged; they never crash the framework.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import types
from pathlib import Path
from typing import Optional

import jsonschema

from config.settings import BENCHMARKS_DIR, BASE_DIR
from core.models import BenchmarkSpec
from utils.logger import logger


# ─────────────────────────────────────────────────────────────
# Schema loading (loaded once at import time)
# ─────────────────────────────────────────────────────────────

_SCHEMA_PATH = BASE_DIR / "config" / "schema.json"


def _load_schema() -> dict:
    try:
        with _SCHEMA_PATH.open(encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:
        logger.warning("Could not load problem schema: %s. Skipping validation.", exc)
        return {}


_PROBLEM_SCHEMA: dict = _load_schema()


# ─────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────

class BenchmarkLoader:
    """
    Discovers and loads all benchmark problems from the benchmarks directory.

    Usage::

        loader = BenchmarkLoader()
        benchmarks = loader.load_all()
    """

    def __init__(self, benchmarks_dir: Optional[Path] = None) -> None:
        self._dir = Path(benchmarks_dir) if benchmarks_dir else BENCHMARKS_DIR
        self._seen_ids: dict[str, str] = {}   # id → directory path

    # ── Public ────────────────────────────────────────────────

    def load_all(
        self,
        topics: Optional[list[str]] = None,
        difficulties: Optional[list[str]] = None,
        problem_ids: Optional[list[str]] = None,
    ) -> list[BenchmarkSpec]:
        """
        Discover and return all valid BenchmarkSpec objects.

        Optional filters:
          *topics*      – only include problems from these topic folders.
          *difficulties* – only include "Easy" / "Medium" / "Hard".
          *problem_ids* – only include specific problem IDs.
        """
        if not self._dir.exists():
            logger.error("Benchmarks directory not found: %s", self._dir)
            return []

        specs: list[BenchmarkSpec] = []

        for prob_dir in sorted(self._dir.rglob("*")):
            if not prob_dir.is_dir():
                continue
            if not (prob_dir / "problem.json").exists():
                continue

            spec = self._load_one(prob_dir)
            if spec is None:
                continue

            # Apply filters
            if topics and spec.topic not in topics:
                continue
            if difficulties and spec.difficulty not in difficulties:
                continue
            if problem_ids and spec.id not in problem_ids:
                continue

            specs.append(spec)

        logger.info("Loaded %d benchmark(s) from %s", len(specs), self._dir)
        return specs

    # ── Private helpers ────────────────────────────────────────

    def _load_one(self, prob_dir: Path) -> Optional[BenchmarkSpec]:
        """
        Load and validate a single problem directory.
        Returns None if anything is invalid.
        """
        json_path = prob_dir / "problem.json"

        # ── 1. Parse JSON ──────────────────────────────────────
        try:
            with json_path.open(encoding="utf-8") as fh:
                meta = json.load(fh)
        except json.JSONDecodeError as exc:
            logger.warning("Skipping %s — invalid JSON: %s", prob_dir, exc)
            return None

        # ── 2. Schema validation ───────────────────────────────
        if _PROBLEM_SCHEMA:
            try:
                jsonschema.validate(instance=meta, schema=_PROBLEM_SCHEMA)
            except jsonschema.ValidationError as exc:
                logger.warning(
                    "Skipping %s — schema violation: %s", prob_dir, exc.message
                )
                return None

        prob_id: str = meta["id"]

        # ── 3. Duplicate detection ─────────────────────────────
        if prob_id in self._seen_ids:
            logger.warning(
                "Duplicate problem ID '%s' in %s (first seen: %s). Skipping.",
                prob_id,
                prob_dir,
                self._seen_ids[prob_id],
            )
            return None
        self._seen_ids[prob_id] = str(prob_dir)

        # ── 4. Required file check ─────────────────────────────
        for required in ("reference.py", "generator.py"):
            if not (prob_dir / required).exists():
                logger.warning(
                    "Skipping '%s' — missing required file: %s", prob_id, required
                )
                return None

        return BenchmarkSpec(
            id=prob_id,
            title=meta["title"],
            topic=meta["topic"],
            subtopic=meta.get("subtopic", ""),
            difficulty=meta["difficulty"],
            tags=meta.get("tags", []),
            function_signature=meta.get("function_signature", ""),
            optimal_time=meta.get("optimal_time", ""),
            optimal_space=meta.get("optimal_space", ""),
            weight=float(meta.get("weight", 1.0)),
            constraints=meta.get("constraints", {}),
            num_test_cases=int(meta.get("num_test_cases", 100)),
            benchmark_dir=str(prob_dir),
        )


# ─────────────────────────────────────────────────────────────
# Module loader utility  (shared with scheduler / runner)
# ─────────────────────────────────────────────────────────────

def load_module_from_path(module_name: str, file_path: str) -> types.ModuleType:
    """
    Dynamically load a Python module from an absolute file path.
    Raises ImportError if the file cannot be loaded.
    """
    path = Path(file_path)
    if not path.exists():
        raise ImportError(f"Module file not found: {file_path}")

    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot create module spec for: {file_path}")

    module = importlib.util.module_from_spec(spec)
    # Prevent leaking into sys.modules to keep evaluations isolated
    try:
        spec.loader.exec_module(module)  # type: ignore[union-attr]
    except Exception as exc:
        raise ImportError(
            f"Error executing module '{module_name}' at {file_path}: {exc}"
        ) from exc
    return module


# ─────────────────────────────────────────────────────────────
# Agent discovery
# ─────────────────────────────────────────────────────────────

def get_agents(agents_dir: Optional[Path] = None) -> list[str]:
    """Return sorted list of agent names (subdirectory names under agents/)."""
    from config.settings import AGENTS_DIR
    directory = Path(agents_dir) if agents_dir else AGENTS_DIR
    if not directory.exists():
        return []
    return sorted(
        d.name for d in directory.iterdir()
        if d.is_dir() and not d.name.startswith(".")
    )
