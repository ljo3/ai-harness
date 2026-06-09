# PART 4: Guardrails
#
# Composable safety checks that run before every loop iteration.
# Each guardrail returns None (OK) or a reason string (stop the loop).
#
# Guardrails catch structural failures — they fire before the model call.
# They are NOT a substitute for a verify step, which catches wrong answers.

from typing import Callable

# (iteration_index, messages) -> None | stop_reason
GuardrailFn = Callable[[int, list], str | None]


def max_iterations(n: int) -> GuardrailFn:
    """Stop the loop after n iterations."""
    def check(iteration: int, messages: list) -> str | None:
        if iteration > n:
            return f"max iterations ({n}) reached"
        return None
    return check


def max_messages(n: int) -> GuardrailFn:
    """Stop the loop when the context grows beyond n messages."""
    def check(iteration: int, messages: list) -> str | None:
        if len(messages) >= n:
            return f"max messages ({n}) reached"
        return None
    return check


def compose(*guardrails: GuardrailFn) -> GuardrailFn:
    """Combine multiple guardrails — first one to fire wins."""
    def check(iteration: int, messages: list) -> str | None:
        for g in guardrails:
            reason = g(iteration, messages)
            if reason is not None:
                return reason
        return None
    return check
