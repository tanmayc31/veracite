"""Subject (vehicle) check.

Answers one question with no model involved: is the cited page about the
vehicle the claim is about?

  subject   the vehicle named in the question; if none is named, the session vehicle
  page      the chunk's year/make/model metadata
  verdict   match | mismatch | unknown  (never "match" by default)

Known limit: only models in CATALOG are recognized. An unrecognized model
name in a question is invisible here, so the check falls back to the session
vehicle. Trim is not in RideReady's metadata, so trim is never checked here.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# normalized model -> normalized make
CATALOG = {
    "camry": "toyota", "corolla": "toyota",
    "accord": "honda", "civic": "honda",
    "explorer": "ford", "f150": "ford",
    "elantra": "hyundai", "sonata": "hyundai",
    "model3": "tesla", "modely": "tesla",
}
MAKES = {"toyota", "honda", "ford", "hyundai", "tesla"}
_YEAR = re.compile(r"\b(19[89]\d|20[0-4]\d)\b")


def norm(s) -> str:
    """'Model 3' -> 'model3', 'F-150' -> 'f150'."""
    return re.sub(r"[\s\-]", "", str(s)).lower()


def _pattern(key: str) -> re.Pattern:
    # allow an optional space or hyphen between characters: model3 ~ "Model 3", f150 ~ "F-150"
    return re.compile(r"\b" + r"[\s\-]?".join(map(re.escape, key)) + r"\b", re.I)


_MODEL_PATTERNS = {k: _pattern(k) for k in CATALOG}
_MAKE_PATTERNS = {m: re.compile(rf"\b{m}\b", re.I) for m in MAKES}


@dataclass(frozen=True)
class Vehicle:
    year: str | None = None
    make: str | None = None
    model: str | None = None
    ambiguous: bool = False

    def label(self) -> str:
        if self.ambiguous:
            return "ambiguous (more than one vehicle named)"
        return " ".join(p for p in (self.year, self.make, self.model) if p) or "none"


def extract_vehicle(text: str | None) -> Vehicle | None:
    """The vehicle named in a piece of text, or None if no vehicle is named."""
    if not text:
        return None
    models = sorted({k for k, p in _MODEL_PATTERNS.items() if p.search(text)})
    makes = sorted({m for m, p in _MAKE_PATTERNS.items() if p.search(text)})
    years = sorted(set(_YEAR.findall(text)))
    if len(models) > 1 or len(years) > 1:
        return Vehicle(ambiguous=True)
    model = models[0] if models else None
    make = CATALOG[model] if model else (makes[0] if len(makes) == 1 else None)
    year = years[0] if years else None
    if not (model or make or year):
        return None
    return Vehicle(year, make, model)


def subject_of(question: str | None, session_vehicle: str | None) -> tuple[Vehicle | None, str]:
    named = extract_vehicle(question)
    if named and (named.model or named.make or named.ambiguous):
        return named, "named in question"
    session = extract_vehicle(session_vehicle)
    if session and named and named.year:  # e.g. "my 2020 one": year from question, car from session
        return Vehicle(named.year, session.make, session.model), "year from question, vehicle from session"
    return session, "session vehicle"


def chunk_vehicle(chunk: dict) -> Vehicle | None:
    if not all(chunk.get(k) for k in ("year", "make", "model")):
        return None
    return Vehicle(str(chunk["year"]).strip(), norm(chunk["make"]), norm(chunk["model"]))


def check_subject(subject: Vehicle | None, chunk: dict) -> tuple[str, str]:
    """Return (verdict, reason)."""
    page = chunk_vehicle(chunk)
    if page is None:
        return "unknown", "chunk has no complete year/make/model metadata"
    if subject is None:
        return "unknown", "no vehicle named and no session vehicle"
    if subject.ambiguous:
        return "unknown", "question names more than one vehicle"
    diffs = []
    for field in ("make", "model", "year"):
        want = getattr(subject, field)
        if want is not None and want != getattr(page, field):
            diffs.append(f"{field}: claim is about {want}, page is about {getattr(page, field)}")
    if diffs:
        return "mismatch", "; ".join(diffs)
    unchecked = [f for f in ("make", "model", "year") if getattr(subject, f) is None]
    note = f" ({', '.join(unchecked)} not stated, not checked)" if unchecked else ""
    return "match", f"page is about {page.label()}{note}"
