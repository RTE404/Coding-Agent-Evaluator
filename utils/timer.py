"""
Timing utilities used throughout the evaluation pipeline.
"""

import time
from contextlib import contextmanager
from typing import Generator


@contextmanager
def timed_block(label: str = "") -> Generator[dict, None, None]:
    """
    Context manager that measures elapsed wall-clock time.

    Usage::

        with timed_block("evaluation") as t:
            do_work()
        print(t["elapsed_seconds"])
    """
    info: dict = {"elapsed_seconds": 0.0, "label": label}
    start = time.perf_counter()
    try:
        yield info
    finally:
        info["elapsed_seconds"] = time.perf_counter() - start


def seconds_to_ms(seconds: float) -> float:
    """Convert seconds to milliseconds."""
    return seconds * 1_000
