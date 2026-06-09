# PART 3: Context / state
#
# Builds initial context for a task.
# trim_context drops old tool results to prevent context rot —
# keeping the system prompt and the most recent N messages.

SYSTEM_PROMPT = (
    "You are a helpful assistant with access to tools.\n"
    "Use tools whenever they help you give a more accurate answer.\n"
    "When you have enough information, respond directly and concisely."
)

MAX_CONTEXT_MESSAGES = 20


def create_context(task: str) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]


def trim_context(messages: list[dict]) -> list[dict]:
    """Keep system prompt + last MAX_CONTEXT_MESSAGES non-system messages."""
    system = [m for m in messages if m["role"] == "system"]
    rest = [m for m in messages if m["role"] != "system"]
    if len(rest) > MAX_CONTEXT_MESSAGES:
        rest = rest[-MAX_CONTEXT_MESSAGES:]
    return system + rest
