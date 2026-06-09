# ─────────────────────────────────────────────
# PART 2: The model
#
# One function. Takes a prompt, returns a string.
# The harness doesn't care what's inside —
# swap the model string to test a different one.
# ─────────────────────────────────────────────

import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        key = os.getenv("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError(
                "OPENROUTER_API_KEY not set. Copy .env.example to .env and add your key."
            )
        _client = AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=key,
        )
    return _client


async def call_model(model: str, prompt: str) -> str:
    response = await _get_client().chat.completions.create(
        model=model,
        max_tokens=64,
        messages=[
            {
                "role": "system",
                "content": "Answer as briefly as possible. One word or number if you can. No punctuation.",
            },
            {"role": "user", "content": prompt},
        ],
    )
    return (response.choices[0].message.content or "").strip()
