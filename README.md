# [ai-harness](https://github.com/ljo3/ai-harness)

A Python implementation of a browser-driving LLM agent and a multi-model eval harness.

Motivated by the code from [this video](https://www.youtube.com/watch?v=C_GG5g38vLU).

---

## What's in here

### `agent/` — browser agent

An LLM agent that controls a real browser via Playwright. The demo task is upvoting a story on Hacker News: the agent navigates to the site, reads the ranked stories, picks the highest-ranked unvoted one, and clicks the upvote arrow.

Key pieces:

| File | Role |
|---|---|
| `harness.py` | Owns the full lifecycle — opens the browser, binds tools, runs the loop, closes on exit |
| `loop.py` | The agent loop: call model → execute tool calls → feed results back → repeat |
| `tools.py` | Tool registry with six browser tools (`navigate`, `click`, `fill`, `get_text`, `get_stories`, `has_class`) |
| `browser.py` | Playwright session wrapper |
| `guardrails.py` | Composable safety checks (max iterations, max messages) that fire before each model call |
| `context.py` | Builds the initial message context for a task |
| `model.py` | OpenAI-compatible client (works with OpenRouter) |

### `eval/` — multi-model eval harness

Runs a fixed dataset of hallucination-prone questions across multiple models in parallel and prints a side-by-side comparison table. Each test case has an `expected` answer and a `trap` — the plausible wrong answer weaker models tend to give.

```
=== COMPARISON ===

model                                  passed    traps  avg_score  avg_latency_ms
-------------------------------------  --------  -----  ---------  --------------
ibm-granite/granite-4.0-h-micro        6 / 8     1      0.75       312
anthropic/claude-haiku-4-5             8 / 8     0      1.00       489
arcee-ai/trinity-large-preview:free    5 / 8     2      0.63       741
```

---

## Setup

Requires Python 3.11+ and [uv](https://github.com/astral-sh/uv).

```bash
make install
```

Copy `.env.example` to `.env` and add your API key:

```bash
cp .env.example .env
# edit .env — set OPENAI_API_KEY (or an OpenRouter key)
```

---

## Usage

Run the browser agent (upvotes a story on Hacker News):

```bash
make agent
```

Run the eval across all configured models:

```bash
make eval
```

---

## Models

The agent and eval use OpenAI-compatible endpoints. By default the eval runs three models via [OpenRouter](https://openrouter.ai):

- `ibm-granite/granite-4.0-h-micro`
- `anthropic/claude-haiku-4-5`
- `arcee-ai/trinity-large-preview:free`

Swap in any OpenRouter model ID in `eval/main.py` or `agent/main.py`.
