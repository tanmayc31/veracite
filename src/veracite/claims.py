"""C3 claim splitter (rule-based, no model).

Turns one RideReady answer into the claims Veracite checks.
- strips the "Answer:" prefix and the "Source: ..." line
- splits into sentences without breaking on "p. 586", "e.g.", "approx." or "4.8"
- skips first-person filler ("I recommend...", "I couldn't find...",
  "Please refer...") and returns it separately, so nothing disappears silently

Known limit: one sentence = one claim. A sentence that packs two facts
("33 psi front and rear; spare 60 psi") is judged as one claim.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_ABBREV = re.compile(r"\b(e\.g|i\.e|approx|pp|p|No|vs|etc)\.", re.I)
_DOT = "\u2024"  # placeholder so abbreviations do not end a sentence
_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"\u201c(])")
_SKIP = re.compile(r"^(I\b|Please refer)")


@dataclass(frozen=True)
class Claim:
    id: str
    trace_id: str
    index: int
    text: str


def split_sentences(answer: str | None) -> tuple[list[str], list[str]]:
    """Return (claims, skipped) as plain strings."""
    if not answer:
        return [], []
    text = re.sub(r"(?im)^\s*Source:.*$", "", answer)
    text = re.sub(r"^\s*Answer:\s*", "", text.strip())
    text = " ".join(text.split())
    text = _ABBREV.sub(lambda m: m.group(0).replace(".", _DOT), text)
    parts = [p.replace(_DOT, ".").strip() for p in _SPLIT.split(text) if p.strip()]
    claims, skipped = [], []
    for p in parts:
        (skipped if _SKIP.match(p) else claims).append(p)
    return claims, skipped


def claims_for_trace(trace: dict) -> tuple[list[Claim], list[str]]:
    texts, skipped = split_sentences(trace.get("answer"))
    return [Claim(f'{trace["id"]}-c{i}', trace["id"], i, t) for i, t in enumerate(texts, 1)], skipped
