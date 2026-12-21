"""C6 evidence checker + C11 verdict rules.

Combines the citation check, the vehicle check and the judge into one
verdict per claim. Rules run in this order; the first that applies wins:

  1. cited page is about another vehicle      -> wrong_vehicle   (even if the text "supports" it)
  2. page vehicle cannot be determined        -> unknown_vehicle (never supported)
  3. judge fails / times out / no record       -> unverified      (never supported)          [T5]
  4. judge says supported, quote not in text  -> unverified
  5. judge says partial (condition dropped)   -> partial
  6. judge says supported, quote found        -> supported
  7. cited page does not support it:
       another retrieved page does             -> found_elsewhere, naming that page        [T4]
       citation not in trace, nothing supports -> fake_citation                           [T3]
       real page, right vehicle, nothing       -> unsupported                             [T6]

Rule 1 runs first, so a wrong-vehicle claim can never come out "supported":
that guarantee comes from this rule, not from the judge.
Failure types follow the three cases in the instructor's feedback.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .citations import norm_page, resolve
from .claims import Claim
from .judge import JudgeError
from .vehicle import check_subject, chunk_vehicle, subject_of

FAILURE_TYPE = {
    "wrong_vehicle": "wrong vehicle",
    "fake_citation": "fake citation",
    "unsupported": "right vehicle, unsupported",
    "partial": "right vehicle, unsupported (scope)",
    "found_elsewhere": "citation points to the wrong page",
}


@dataclass
class ClaimVerdict:
    claim_id: str
    trace_id: str
    claim: str
    question: str
    session_vehicle: str
    subject: str
    subject_source: str
    citation: str                 # valid / invalid / no_citation
    cited_pages: list
    passage: str
    passage_vehicle: str
    subject_check: str            # match / mismatch / unknown
    subject_reason: str
    support: str                  # supported / partial / not_supported / unverified / not_judged
    support_reason: str = ""
    judge_quote: str = ""
    quote_found: bool = False
    judge_source: str = ""
    found_elsewhere_page: str | None = None
    elsewhere_quote: str = ""
    elsewhere_reason: str = ""
    verdict: str = ""
    failure_type: str | None = None
    notes: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _merge(a: str, b: str, min_overlap: int = 20) -> str | None:
    """Join a and b if the end of a repeats the start of b (RideReady chunks overlap)."""
    for k in range(min(len(a), len(b)), min_overlap - 1, -1):
        if a.endswith(b[:k]):
            return a + b[k:]
    return None


def _passage(chunks: list[dict]) -> str:
    """One passage per page. Overlapping chunks are merged so a sentence that
    crosses a chunk seam stays whole (dev review: N06-c2's quote crossed one)."""
    parts: list[str] = []
    for c in chunks:
        t = (c.get("text") or "").strip()
        if not t or any(t in p for p in parts):
            continue
        for i, p in enumerate(parts):
            m = _merge(p, t) or _merge(t, p)  # retrieval order is by similarity, not page order
            if m:
                parts[i] = m
                break
        else:
            parts.append(t)
    return "\n---\n".join(parts)


def _label(chunks: list[dict]) -> str:
    v = chunk_vehicle(chunks[0]) if chunks else None
    return v.label() if v else "unknown"


def check_claim(claim: Claim, trace: dict, judge, subject_check: bool = True) -> ClaimVerdict:
    retrieved = trace.get("retrieved") or []
    subject, how = subject_of(trace.get("question"), trace.get("vehicle"))
    status, checks = resolve(trace.get("answer"), retrieved)

    cited_pages = [c.page for c in checks]
    cited_chunks = [ch for c in checks for ch in c.chunks]
    citation = ("no_citation" if status == "no_citation"
                else "valid" if any(c.status == "valid" for c in checks) else "invalid")

    v = ClaimVerdict(
        claim_id=claim.id, trace_id=claim.trace_id, claim=claim.text,
        question=trace.get("question", ""), session_vehicle=trace.get("vehicle", ""),
        subject=subject.label() if subject else "none", subject_source=how,
        citation=citation, cited_pages=cited_pages,
        passage=_passage(cited_chunks), passage_vehicle=_label(cited_chunks),
        subject_check="unknown", subject_reason="", support="not_judged")

    if citation == "no_citation":
        v.verdict = "no_citation"
        return v

    # Rules 1-2: vehicle, on the cited chunks (or, for an invalid citation, on what was retrieved)
    if cited_chunks:
        results = [check_subject(subject, ch) for ch in cited_chunks] if subject_check else []
        verdicts = {r[0] for r in results}
        if "mismatch" in verdicts:
            v.subject_check, v.subject_reason = "mismatch", next(r[1] for r in results if r[0] == "mismatch")
            v.verdict = "wrong_vehicle"
            return _finish(v)
        if "unknown" in verdicts:
            v.subject_check, v.subject_reason = "unknown", next(r[1] for r in results if r[0] == "unknown")
            v.verdict = "unknown_vehicle"
            return _finish(v)
        if subject_check:
            v.subject_check, v.subject_reason = "match", results[0][1]
        else:
            v.subject_check, v.subject_reason = "skipped", "subject check turned off (--no-subject-check)"

        # Rules 3-6: judge the claim against the cited passage
        try:
            r = judge.judge(claim.text, v.passage, v.passage_vehicle, ",".join(cited_pages))
        except JudgeError as e:
            v.support, v.support_reason = "unverified", f"{type(e).__name__}: {e}"
            v.verdict = "unverified"
            return _finish(v)
        v.support, v.support_reason = r.label, r.reason
        v.judge_quote, v.quote_found, v.judge_source = r.quote, r.quote_found, r.source
        if r.label == "supported" and not r.quote_found:
            v.support, v.verdict = "unverified", "unverified"
            v.notes.append("judge said supported but its quote is not in the passage")
            return _finish(v)
        if r.label == "partial":
            v.verdict = "partial"
            return _finish(v)
        if r.label == "supported":
            v.verdict = "supported"
            return _finish(v)
    else:
        v.notes.append("cited page(s) not in the trace")

    # Rule 7: not supported where cited -> look on the other retrieved pages
    page = _search_elsewhere(claim, subject, retrieved, set(cited_pages), judge, v, subject_check)
    if page:
        v.found_elsewhere_page, v.verdict = page, "found_elsewhere"
    elif citation == "invalid":
        v.verdict = "fake_citation"
    else:
        v.verdict = "unsupported"
    return _finish(v)


def _search_elsewhere(claim, subject, retrieved, cited, judge, v, subject_check=True) -> str | None:
    by_page: dict[str, list] = {}
    for ch in retrieved:
        p = norm_page(ch.get("page"))
        if p not in cited and (not subject_check or check_subject(subject, ch)[0] == "match"):
            by_page.setdefault(p, []).append(ch)
    for p, chunks in by_page.items():
        try:
            r = judge.judge(claim.text, _passage(chunks), _label(chunks), p)
        except JudgeError as e:
            v.notes.append(f"could not check p.{p}: {type(e).__name__}")
            continue
        if r.label == "supported" and r.quote_found:
            v.elsewhere_quote, v.elsewhere_reason = r.quote, r.reason
            return p
    return None


def _finish(v: ClaimVerdict) -> ClaimVerdict:
    v.failure_type = FAILURE_TYPE.get(v.verdict)
    return v
