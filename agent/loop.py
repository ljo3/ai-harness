# PART 5: The agent loop
#
# Call model → use tools → feed result back → repeat.
# Stops when the model gives a final answer or a guardrail fires.

import json
import sys
from dataclasses import dataclass, field
from typing import Literal

from agent.guardrails import GuardrailFn
from agent.model import get_client
from agent.tools import ToolRegistry


@dataclass
class ToolEvent:
    tool: str
    args: dict
    result: str


@dataclass
class LoopIteration:
    index: int
    outcome: Literal["tool_calls", "answer"]
    tool_events: list[ToolEvent]
    context_size: int


@dataclass
class LoopResult:
    answer: str
    iterations: int
    trace: list[LoopIteration]
    stopped_by: Literal["model", "guardrail"]


async def run_loop(
    model: str,
    messages: list[dict],
    tools: ToolRegistry,
    guardrails: list[GuardrailFn] | None = None,
) -> LoopResult:
    trace: list[LoopIteration] = []

    while True:
        iteration_index = len(trace) + 1

        # ── Guardrail check ───────────────────
        if guardrails:
            for check in guardrails:
                reason = check(iteration_index, messages)
                if reason is not None:
                    print(f"\n[guardrail] stopped — {reason}")
                    return LoopResult(
                        answer=f"(stopped by guardrail: {reason})",
                        iterations=len(trace),
                        trace=trace,
                        stopped_by="guardrail",
                    )

        # ── Model call ────────────────────────
        print(f"[iter {iteration_index}] calling model... ", end="", flush=True)
        response = await get_client().chat.completions.create(
            model=model,
            messages=messages,
            tools=tools.definitions,
        )

        choice = response.choices[0]
        context_size = len(messages)
        print(choice.finish_reason)

        # Serialize the assistant message back into the history.
        # exclude_none keeps the dict clean but preserves content=null
        # for tool_calls turns (the API expects it present).
        msg_dict = choice.message.model_dump(exclude_unset=True)
        messages.append(msg_dict)

        # ── Final answer ──────────────────────
        if choice.finish_reason == "stop":
            trace.append(LoopIteration(
                index=iteration_index,
                outcome="answer",
                tool_events=[],
                context_size=context_size,
            ))
            return LoopResult(
                answer=choice.message.content or "(no response)",
                iterations=len(trace),
                trace=trace,
                stopped_by="model",
            )

        # ── Tool calls → execute → loop ───────
        if choice.finish_reason == "tool_calls":
            tool_events: list[ToolEvent] = []

            for call in choice.message.tool_calls or []:
                name = call.function.name
                args = json.loads(call.function.arguments)

                tool = tools.by_name.get(name)
                print(f"           → {name}({json.dumps(args)}) ... ", end="", flush=True)
                try:
                    result = (
                        await tool.execute(args) if tool else f'Unknown tool: "{name}"'
                    )
                    print("done")
                except Exception as exc:
                    result = f"Error: {exc}"
                    print("error")

                tool_events.append(ToolEvent(tool=name, args=args, result=result))
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result,
                })

            trace.append(LoopIteration(
                index=iteration_index,
                outcome="tool_calls",
                tool_events=tool_events,
                context_size=context_size,
            ))
