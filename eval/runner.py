# ─────────────────────────────────────────────
# PART 4: The runner
#
# Loops over every test case, calls the model,
# scores the result, and collects the numbers.
#
# The model and scorer are passed in as args —
# swap either one without touching this file.
# ─────────────────────────────────────────────

import time
from dataclasses import dataclass

from eval.dataset import TestCase
from eval.model import call_model
from eval.scorers import ScorerFn


@dataclass
class RunResult:
    id: str
    expected: str
    actual: str
    trap: str | None        # the wrong answer we expected it to give
    fell_for_trap: bool     # true if it said the trap answer instead
    score: float
    passed: bool
    latency_ms: float


@dataclass
class EvalRun:
    model: str
    results: list[RunResult]
    passed: int
    total: int
    avg_score: float
    avg_latency_ms: float


async def run_eval(cases: list[TestCase], model: str, scorer: ScorerFn) -> EvalRun:
    results: list[RunResult] = []

    for case in cases:
        start = time.monotonic()
        actual = await call_model(model, case.input)
        latency_ms = (time.monotonic() - start) * 1000

        score = scorer(actual, case.expected)
        fell_for_trap = (
            case.trap is not None
            and case.trap.lower() in actual.lower()
        )

        results.append(RunResult(
            id=case.id,
            expected=case.expected,
            actual=actual,
            trap=case.trap,
            fell_for_trap=fell_for_trap,
            score=score,
            passed=score >= 1.0,
            latency_ms=latency_ms,
        ))

    passed = sum(1 for r in results if r.passed)
    total = len(results)
    avg_score = sum(r.score for r in results) / total
    avg_latency_ms = sum(r.latency_ms for r in results) / total

    return EvalRun(
        model=model,
        results=results,
        passed=passed,
        total=total,
        avg_score=avg_score,
        avg_latency_ms=avg_latency_ms,
    )
