import os
import time
import tracemalloc
import concurrent.futures
from core.loader import load_module_from_path

def run_solution(solve_fn, args):
    """Run a solution and measure basic runtime and memory."""
    tracemalloc.start()
    start_time = time.perf_counter()
    
    try:
        if isinstance(args, tuple):
            result = solve_fn(*args)
        else:
            result = solve_fn(args)
        error = None
    except Exception as e:
        result = None
        error = str(e)
        
    end_time = time.perf_counter()
    _, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    runtime = end_time - start_time
    return result, runtime, peak_memory, error

def run_tests_concurrently(agent_solve_fn, tests):
    """Run tests sequentially (safe) or concurrently if thread-safe. Going sequential to avoid memory trace overlap for MVP."""
    results = []
    for test in tests:
        results.append(run_solution(agent_solve_fn, test))
    return results
