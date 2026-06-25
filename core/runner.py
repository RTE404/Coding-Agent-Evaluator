"""
Solution runner — executes a single solve() call and captures:
  - return value
  - wall-clock runtime (seconds)
  - peak memory usage (bytes)
  - error message / failure type

Failure classification
──────────────────────
  wrong_answer       – executed successfully but output ≠ reference
  runtime_exception  – raised an exception during execution
  timeout            – exceeded SOLUTION_TIMEOUT_SECONDS
  syntax_error       – module failed to import (SyntaxError / ImportError)
  empty_output       – returned None when a value was expected
"""

from __future__ import annotations

import signal
import time
import tracemalloc
from typing import Any, Optional

from config.settings import SOLUTION_TIMEOUT_SECONDS

# Windows does not support SIGALRM — use threading-based timeout instead.
import threading


# ─────────────────────────────────────────────────────────────
# Failure-type constants
# ─────────────────────────────────────────────────────────────

FAILURE_WRONG_ANSWER     = "wrong_answer"
FAILURE_RUNTIME_EXCEPTION = "runtime_exception"
FAILURE_TIMEOUT          = "timeout"
FAILURE_SYNTAX_ERROR     = "syntax_error"
FAILURE_EMPTY_OUTPUT     = "empty_output"


# ─────────────────────────────────────────────────────────────
# Core execution primitive
# ─────────────────────────────────────────────────────────────

def run_solution(
    solve_fn: Any,
    args: Any,
    timeout: float = SOLUTION_TIMEOUT_SECONDS,
) -> tuple[Any, float, int, Optional[str], str]:
    """
    Execute ``solve_fn`` with the given args.

    Returns
    ───────
    (result, runtime_seconds, peak_memory_bytes, error_message, failure_type)
    """
    result_container: list = [None]
    error_container: list = [None]
    failure_type_container: list = [""]
    runtime_container: list = [0.0]
    memory_container: list = [0]
    finished = threading.Event()

    def _target() -> None:
        tracemalloc.start()
        t0 = time.perf_counter()
        try:
            if isinstance(args, tuple):
                result_container[0] = solve_fn(*args)
            else:
                result_container[0] = solve_fn(args)
        except Exception as exc:
            error_container[0] = str(exc)
            failure_type_container[0] = FAILURE_RUNTIME_EXCEPTION
        finally:
            runtime_container[0] = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            memory_container[0] = peak
            tracemalloc.stop()
            finished.set()

    thread = threading.Thread(target=_target, daemon=True)
    thread.start()
    timed_out = not finished.wait(timeout=timeout)

    if timed_out:
        return None, timeout, 0, "Execution timed out", FAILURE_TIMEOUT

    result = result_container[0]
    error = error_container[0]
    failure_type = failure_type_container[0]
    runtime = runtime_container[0]
    memory = memory_container[0]

    if error is None and result is None:
        failure_type = FAILURE_EMPTY_OUTPUT
        error = "solve() returned None"

    return result, runtime, memory, error, failure_type


# ─────────────────────────────────────────────────────────────
# Batch runner
# ─────────────────────────────────────────────────────────────

def run_tests_sequentially(
    solve_fn: Any,
    tests: list[Any],
    timeout: float = SOLUTION_TIMEOUT_SECONDS,
) -> list[tuple[Any, float, int, Optional[str], str]]:
    """
    Run ``solve_fn`` on every test case and collect results.

    Sequential execution is used to avoid tracemalloc interference
    across threads.  The scheduler parallelises at the job level
    (different agent × problem pairs), not at the test-case level.
    """
    return [run_solution(solve_fn, test, timeout) for test in tests]


# ─────────────────────────────────────────────────────────────
# Failure classifier
# ─────────────────────────────────────────────────────────────

def classify_failures(
    results: list[tuple[Any, float, int, Optional[str], str]],
) -> dict[str, int]:
    """
    Aggregate failure types from a list of run_solution results.
    Returns a dict mapping failure_type → count.
    """
    counts: dict[str, int] = {}
    for _, _, _, err, ftype in results:
        if err is not None:
            counts[ftype] = counts.get(ftype, 0) + 1
    return counts
