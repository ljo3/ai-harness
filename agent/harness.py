# PART 6: The harness
#
# Owns the full lifecycle: opens the environment, creates tools,
# runs the loop, verifies the answer, closes the environment.
#
# This is the architectural constraint that makes this a real harness:
#
#   run_harness()
#     ├── session = BrowserSession()      ← harness opens the environment
#     ├── tools   = create_tools(session) ← tools are bound to this session
#     ├── messages = create_context(task) ← fresh context for this task
#     ├── result  = await run_loop(...)   ← loop runs inside the environment
#     └── session.close()                 ← always, even on error
#
# Tools don't manage the browser. They don't know about the browser lifecycle.

from collections.abc import Callable
from dataclasses import dataclass

from agent.browser import BrowserSession
from agent.context import create_context
from agent.guardrails import GuardrailFn
from agent.loop import LoopResult, run_loop
from agent.tools import ToolHooks, create_tools

VerifyFn = Callable[[str], tuple[bool, str]]


@dataclass
class HarnessResult:
    answer: str
    loop_result: LoopResult
    verified: bool
    verify_message: str


async def run_harness(
    model: str,
    task: str,
    verify_fn: VerifyFn | None = None,
    guardrails: list[GuardrailFn] | None = None,
    hooks: ToolHooks | None = None,
) -> HarnessResult:
    session = BrowserSession()
    try:
        await session.open()                          # harness opens
        tools = create_tools(session, hooks)          # tools bound to session
        messages = create_context(task)               # fresh context

        result = await run_loop(model, messages, tools, guardrails)

        verified = True
        verify_message = "(no verify step)"
        if verify_fn is not None:
            verified, verify_message = verify_fn(result.answer)
            symbol = "✓ PASS" if verified else "✗ FAIL"
            print(f"Verify:  {symbol} — {verify_message}")

        return HarnessResult(
            answer=result.answer,
            loop_result=result,
            verified=verified,
            verify_message=verify_message,
        )
    finally:
        await session.close()                         # harness closes — always
