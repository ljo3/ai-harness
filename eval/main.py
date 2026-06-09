# ─────────────────────────────────────────────
# PART 5: The output
#
# Run the same dataset across multiple models
# and print a side-by-side comparison.
#
# This is the key value of an eval harness:
# the same test, run consistently, so you can
# compare models or catch regressions over time.
# ─────────────────────────────────────────────

import asyncio

from eval.dataset import dataset
from eval.runner import EvalRun, RunResult, run_eval
from eval.scorers import score_contains

# Swap any OpenRouter model ID here
MODELS = [
    "ibm-granite/granite-4.0-h-micro",
    "anthropic/claude-haiku-4-5",
    "arcee-ai/trinity-large-preview:free",
]


def _print_table(rows: list[dict]) -> None:
    if not rows:
        return
    headers = list(rows[0].keys())
    widths = {h: len(str(h)) for h in headers}
    for row in rows:
        for h in headers:
            widths[h] = max(widths[h], len(str(row.get(h, ""))))

    header_line = "  ".join(str(h).ljust(widths[h]) for h in headers)
    sep_line = "  ".join("-" * widths[h] for h in headers)
    print(header_line)
    print(sep_line)
    for row in rows:
        print("  ".join(str(row.get(h, "")).ljust(widths[h]) for h in headers))


def print_run(run: EvalRun) -> None:
    print(f"\n=== {run.model} ===\n")
    _print_table([
        {
            "id": r.id,
            "passed": "✓" if r.passed else "✗",
            "trap": "🪤" if r.fell_for_trap else "",
            "expected": r.expected,
            "actual": r.actual,
            "latency_ms": f"{r.latency_ms:.0f}",
        }
        for r in run.results
    ])


def print_comparison(runs: list[EvalRun]) -> None:
    print("\n=== COMPARISON ===\n")
    _print_table([
        {
            "model": run.model,
            "passed": f"{run.passed} / {run.total}",
            "traps": sum(1 for r in run.results if r.fell_for_trap),
            "avg_score": f"{run.avg_score:.2f}",
            "avg_latency_ms": f"{run.avg_latency_ms:.0f}",
        }
        for run in runs
    ])


async def main() -> None:
    # Run all models in parallel against the same dataset
    runs = await asyncio.gather(
        *[run_eval(dataset, model, score_contains) for model in MODELS]
    )
    for run in runs:
        print_run(run)
    print_comparison(list(runs))


if __name__ == "__main__":
    asyncio.run(main())
