# AGENTS.md — Coding Agent Evaluation Framework

## Repository Overview
This is a benchmark for evaluating AI coding agents (Claude, Codex, Gemini, OpenCode) on algorithmic problems. Agents submit `solve()` functions that are tested for correctness, optimality, runtime, and code quality.

## Adding a New Problem
1. Create `problems/<name>/` with:
   - `problem.json` — metadata (name, difficulty, optimal_time, optimal_space)
   - `reference.py` — reference `solve()` implementation
   - `generator.py` — `generate_tests(num_tests)` returning list of test args
2. Add agent solutions at `agents/<agent_name>/<problem_name>.py`

## Adding a New Agent
1. Create `agents/<agent_name>/` directory
2. Place solution files named `<problem_id>.py` with a `solve()` function

## Coding Conventions
- Solution functions must be named `solve`
- Test arguments are passed as individual args (`solve(*args)`) or single value
- Do not add comments unless necessary for readability
- Follow Python standard library only (no third-party deps in solutions)
- Use `ruff` linting (configured in project)

## Running
```bash
python main.py
```

## Key Files

| File | Purpose |
|------|---------|
| `main.py` | Entry point, orchestrates evaluation |
| `core/loader.py` | Loads problems, agents, modules |
| `core/runner.py` | Runs solutions with timing/memory tracking |
| `core/scorer.py` | Prints leaderboard |
| `evaluators/correctness.py` | Compares output against reference |
| `evaluators/optimality.py` | LLM-based complexity analysis |
| `evaluators/runtime.py` | Runtime comparison against reference |
| `evaluators/quality.py` | Cyclomatic complexity + linting + LLM review |

## Scoring Weights
- Correctness: 50%
- Optimality: 25%
- Runtime: 10%
- Quality: 15%

## Notes
- Optimality and Quality evaluators use Gemini API (configured in `.env`)
- Solutions should target optimal time/space from problem.json
