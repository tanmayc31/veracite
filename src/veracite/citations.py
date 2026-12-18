"""C4 citation resolver.

Finds the pages an answer cites and checks each one against the chunks
RideReady actually retrieved for that answer. No model is involved.

Statuses
  valid        the cited page is among the retrieved chunks
  invalid      the cited page is not in the trace (fabricated or stale citation)
  no_citation  the answer cites no page at all (declines usually look like this)

The page is the key, not the section name: in RideReady's index many
sections are just "General", so section names are kept for display only.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_RANGE = re.compile(r"\bpp\.\s*(\d+)\s*[-–]\s*(\d+)", re.I)
_SINGLE = re.compile(r"\b(?:p\.|page)\s*(\d+)", re.I)
_SOURCE = re.compile(r"Source:\s*(.+?),\s*Owner.?s Manual", re.I)
_MAX_RANGE = 20  # a "pp. 3-900" typo should not expand into 898 pages


@dataclass(frozen=True)
class Citation:
    page: str
    section: str | None


@dataclass
class CitationCheck:
    page: str
    section: str | None
    status: str  # "valid" or "invalid"
    chunks: list = field(default_factory=list)


def norm_page(p) -> str:
    """Pages arrive as int (pre-fix RideReady) or str (current index)."""
    return str(p).strip().lstrip("0") or "0"


def parse_citations(answer: str | None) -> list[Citation]:
    if not answer:
        return []
    m = _SOURCE.search(answer)
    section = m.group(1).strip() if m else None

    pages: list[str] = []
    for a, b in _RANGE.findall(answer):
        lo, hi = int(a), int(b)
        if lo <= hi and hi - lo <= _MAX_RANGE:
            pages += [str(n) for n in range(lo, hi + 1)]
    pages += _SINGLE.findall(_RANGE.sub(" ", answer))

    seen, out = set(), []
    for p in pages:
        p = norm_page(p)
        if p not in seen:
            seen.add(p)
            out.append(Citation(p, section))
    return out


def resolve(answer: str | None, retrieved: list[dict]) -> tuple[str, list[CitationCheck]]:
    """Return ("no_citation", []) or ("cited", [one CitationCheck per cited page])."""
    cites = parse_citations(answer)
    if not cites:
        return "no_citation", []
    checks = []
    for c in cites:
        hits = [r for r in retrieved if norm_page(r.get("page")) == c.page]
        checks.append(CitationCheck(c.page, c.section, "valid" if hits else "invalid", hits))
    return "cited", checks
