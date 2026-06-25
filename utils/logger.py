"""
Structured logging for the evaluation framework.

Writes timestamped log entries to stdout and to a rotating file
under output/logs/.  Import the module-level `logger` in any module.
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler


def _build_logger(name: str = "eval_framework") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # already configured (e.g. re-imported)

    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        fmt="%(asctime)s [%(levelname)-8s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── Console handler (INFO and above) ──────────────────────
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # ── File handler (DEBUG and above, max 5 MB × 3 files) ────
    try:
        from config.settings import LOGS_DIR
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        fh = RotatingFileHandler(
            LOGS_DIR / "eval_framework.log",
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        )
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    except Exception:
        pass  # file logging is best-effort

    return logger


logger: logging.Logger = _build_logger()
