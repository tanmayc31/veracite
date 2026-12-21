import json
from pathlib import Path

from veracite.claims import Claim
from veracite.judge import JudgeResult, JudgeTimeout, RecordedJudge
from veracite.verdict import check_claim

CAMRY = {"year": "2023", "make": "Toyota", "model": "Camry"}
P588 = {**CAMRY, "page": "588", "section": "8-1. Specifications", "text": "Front: 35 psi Rear: 35 psi Spare: 60 psi"}
P586 = {**CAMRY, "page": "586", "section": "8-1. Specifications", "text": "Front: 33 psi Rear: 33 psi Spare: 60 psi"}


class FakeJudge:
    """Answers by page: {page: label} or {page: exception}. Quotes come from the passage."""

    def __init__(self, by_page):
        self.by_page, self.calls = by_page, []

    def judge(self, claim, passage, vehicle, page):
        self.calls.append(page)
        out = self.by_page[page]
        if isinstance(out, Exception):
            raise out
        quote = passage.split()[0] if out != "not_supported" else ""
        return JudgeResult(out, quote, "fake", bool(quote), "fake", "{}")


def trace(answer, retrieved, question="What is the recommended tire pressure?", vehicle="2023 Toyota Camry"):
    return {"id": "T", "question": question, "vehicle": vehicle, "answer": answer, "retrieved": retrieved}


def claim(text):
    return Claim("T-c1", "T", 1, text)


def test_supported_path():
    t = trace("Answer: Front is 35 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588])
    v = check_claim(claim("Front is 35 psi."), t, FakeJudge({"588": "supported"}))
    assert v.verdict == "supported" and v.failure_type is None


def test_T4_wrong_page_cited_and_right_page_retrieved_is_found_elsewhere():
    # Constructed: "33 psi" is on p.586, but the answer cites p.588.
    t = trace("Answer: Front is 33 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588, P586])
    v = check_claim(claim("Front is 33 psi."), t, FakeJudge({"588": "not_supported", "586": "supported"}))
    assert v.verdict == "found_elsewhere" and v.found_elsewhere_page == "586"


def test_T3_page_not_in_trace_and_nothing_supports_is_fake_citation():
    t = trace("Answer: Front is 33 psi.\nSource: Specifications, Owner's Manual p. 999.", [P588])
    v = check_claim(claim("Front is 33 psi."), t, FakeJudge({"588": "not_supported"}))
    assert v.citation == "invalid" and v.verdict == "fake_citation" and v.failure_type == "fake citation"


def test_invalid_citation_but_supported_on_a_retrieved_page_is_found_elsewhere():
    t = trace("Answer: Front is 33 psi.\nSource: Specifications, Owner's Manual p. 999.", [P586])
    v = check_claim(claim("Front is 33 psi."), t, FakeJudge({"586": "supported"}))
    assert v.verdict == "found_elsewhere" and v.found_elsewhere_page == "586"


def test_T5_judge_timeout_is_unverified_never_supported():
    t = trace("Answer: Front is 35 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588])
    v = check_claim(claim("Front is 35 psi."), t, FakeJudge({"588": JudgeTimeout("slow")}))
    assert v.verdict == "unverified" and v.support == "unverified"


def test_T5_no_recorded_answer_and_no_model_is_unverified(tmp_path):
    t = trace("Answer: Front is 35 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588])
    v = check_claim(claim("Front is 35 psi."), t, RecordedJudge(tmp_path / "empty.jsonl"))
    assert v.verdict == "unverified"


def test_T6_right_vehicle_real_page_not_supported_is_unsupported():
    t = trace("Answer: Front is 40 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588])
    v = check_claim(claim("Front is 40 psi."), t, FakeJudge({"588": "not_supported"}))
    assert v.verdict == "unsupported" and v.failure_type == "right vehicle, unsupported"


def test_partial_is_its_own_verdict_with_scope_failure_type():
    t = trace("Answer: Front is 35 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588])
    v = check_claim(claim("Front is 35 psi for your vehicle."), t, FakeJudge({"588": "partial"}))
    assert v.verdict == "partial" and v.failure_type == "right vehicle, unsupported (scope)"


def test_supported_with_quote_not_in_passage_is_unverified():
    class LyingJudge:
        def judge(self, *a):
            return JudgeResult("supported", "Front: 99 psi", "x", False, "fake", "{}")
    t = trace("Answer: Front is 35 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588])
    v = check_claim(claim("Front is 35 psi."), t, LyingJudge())
    assert v.verdict == "unverified" and v.notes


def test_x04_wrong_vehicle_even_if_judge_would_say_supported():
    path = Path(__file__).parents[1] / "data/recorded/traces_v1.jsonl"
    t = next(json.loads(l) for l in path.read_text().splitlines() if json.loads(l)["id"] == "X04")
    j = FakeJudge({p: "supported" for p in ["30", "33", "241"]})
    v = check_claim(claim("To open the frunk on your Tesla Model Y, make sure the vehicle is in Park."), t, j)
    assert v.verdict == "wrong_vehicle" and v.failure_type == "wrong vehicle"
    assert j.calls == []  # the judge is never asked: the vehicle rule decides first


def test_missing_metadata_is_unknown_vehicle_never_supported():
    bare = {"page": "588", "text": "Front: 35 psi"}
    t = trace("Answer: Front is 35 psi.\nSource: Specifications, Owner's Manual p. 588.", [bare])
    v = check_claim(claim("Front is 35 psi."), t, FakeJudge({"588": "supported"}))
    assert v.verdict == "unknown_vehicle"


def test_overlapping_chunks_of_one_page_merge_so_a_quote_can_span_the_seam():
    # Dev review: N06-c2's supporting quote on p.618 crossed a chunk seam.
    from veracite.verdict import _passage
    a = {"text": "Check the tire pressure and adjust the pressure to the specified level. The label is on the driver si"}
    b = {"text": "adjust the pressure to the specified level. The label is on the driver side doorjamb. Calibrate after."}
    merged = _passage([b, a])  # retrieval order is by similarity, not page order
    assert "and adjust the pressure to the specified level. The label is on the driver side doorjamb." in merged
    assert "---" not in merged


def test_found_elsewhere_keeps_the_judges_quote_and_reason():
    t = trace("Answer: Front is 33 psi.\nSource: Specifications, Owner's Manual p. 588.", [P588, P586])
    v = check_claim(claim("Front is 33 psi."), t, FakeJudge({"588": "not_supported", "586": "supported"}))
    assert v.found_elsewhere_page == "586" and v.elsewhere_quote and v.elsewhere_reason == "fake"


def test_no_subject_check_lets_a_non_car_app_reach_the_judge():
    # A non-car RAG app: chunks have no year/make/model.
    doc = {"page": "12", "text": "Refunds are issued within 30 days."}
    t = trace("Answer: Refunds take 30 days.\nSource: Policy, Owner's Manual p. 12.", [doc],
              question="How long do refunds take?", vehicle="")
    on = check_claim(claim("Refunds take 30 days."), t, FakeJudge({"12": "supported"}))
    off = check_claim(claim("Refunds take 30 days."), t, FakeJudge({"12": "supported"}), subject_check=False)
    assert on.verdict == "unknown_vehicle"
    assert off.verdict == "supported" and off.subject_check == "skipped"
