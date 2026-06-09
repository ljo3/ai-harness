# ─────────────────────────────────────────────
# PART 3: The scorers
#
# A scorer takes the model's output and the
# expected output, and returns 0 (wrong) or 1
# (correct). Partial credit is also fine.
#
# Pick the scorer that fits your task.
# Exact match is too strict for most real output.
# ─────────────────────────────────────────────

from typing import Callable

ScorerFn = Callable[[str, str], float]

# Map number words to digits so "Three" and "3" are treated as equal.
# Models answer the same question differently — this shouldn't count as wrong.
_NUMBER_WORDS: dict[str, str] = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
    "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
    "ten": "10", "eleven": "11", "twelve": "12",
}

import re

_NUMBER_WORD_PATTERN = re.compile(
    r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b"
)


def _normalize(text: str) -> str:
    return _NUMBER_WORD_PATTERN.sub(
        lambda m: _NUMBER_WORDS[m.group()],
        text.strip().lower(),
    )


def score_exact_match(actual: str, expected: str) -> float:
    """Pass only if output exactly equals expected."""
    return 1.0 if _normalize(actual) == _normalize(expected) else 0.0


def score_contains(actual: str, expected: str) -> float:
    """Pass if output contains expected anywhere — more forgiving."""
    return 1.0 if _normalize(expected) in _normalize(actual) else 0.0


def score_keywords(actual: str, keywords: list[str]) -> float:
    """Partial credit: what fraction of keywords appear in the output?"""
    if not keywords:
        return 0.0
    text = _normalize(actual)
    hits = sum(1 for k in keywords if _normalize(k) in text)
    return hits / len(keywords)
