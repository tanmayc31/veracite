import json
from pathlib import Path

from veracite.vehicle import check_subject, extract_vehicle, subject_of

DATA = Path(__file__).parents[1] / "data/recorded"


def traces():
    return {json.loads(l)["id"]: json.loads(l) for l in (DATA / "traces_v1.jsonl").read_text().splitlines()}


def camry(page="312"):
    return {"year": "2023", "make": "Toyota", "model": "Camry", "page": page, "text": "..."}


def test_T1_prefix_rerun_f150_questions_on_camry_chunks_are_mismatch():
    # Real rerun on RideReady pre-fix 42bb7b3 (no session vehicle existed then).
    rec = json.loads((DATA / "t1_prefix_retrieval.json").read_text())
    rows = [r for r in rec["rows"] if r["id"].startswith("F")]
    assert len(rows) == 3
    for r in rows:
        subject, _ = subject_of(r["question"], None)
        top = r["retrieved"][0]
        verdict, reason = check_subject(subject, top)
        assert verdict == "mismatch", (r["id"], reason)
        assert "make" in reason


def test_T1_same_chunk_without_metadata_is_unknown_never_match():
    subject, _ = subject_of("How do I set adaptive cruise control on my Ford F-150?", None)
    verdict, _ = check_subject(subject, {"page": "312", "text": "..."})
    assert verdict == "unknown"


def test_T2_x01_f150_question_in_explorer_session_is_mismatch_on_model():
    t = traces()["X01"]
    subject, how = subject_of(t["question"], t["vehicle"])
    assert how == "named in question"
    assert t["retrieved"], "X01 should have retrieved Explorer chunks"
    for c in t["retrieved"]:
        verdict, reason = check_subject(subject, c)
        assert verdict == "mismatch" and "model" in reason and "make" not in reason


def test_x04_model_y_question_answered_from_model3_manual_is_mismatch():
    t = traces()["X04"]
    subject, _ = subject_of(t["question"], t["vehicle"])
    verdicts = {check_subject(subject, c)[0] for c in t["retrieved"]}
    assert verdicts == {"mismatch"}


def test_x05_wrong_year_is_mismatch():
    t = traces()["X05"]
    subject, _ = subject_of(t["question"], t["vehicle"])
    verdict, reason = check_subject(subject, t["retrieved"][0])
    assert verdict == "mismatch" and "year" in reason


def test_model3_spelling_without_space_matches_model_3():
    subject, _ = subject_of("How do I open the glovebox in my Model 3?", "2024 Tesla Model3")
    chunk = {"year": "2024", "make": "Tesla", "model": "Model3", "page": "35", "text": "..."}
    assert check_subject(subject, chunk)[0] == "match"


def test_no_vehicle_named_uses_session_vehicle():
    t = traces()["N02"]
    subject, how = subject_of(t["question"], t["vehicle"])
    assert how == "session vehicle"
    assert {check_subject(subject, c)[0] for c in t["retrieved"]} == {"match"}


def test_unstated_year_is_reported_not_assumed():
    subject, _ = subject_of("How do I set cruise control on my Toyota Camry?", None)
    verdict, reason = check_subject(subject, camry())
    assert verdict == "match" and "year not stated" in reason


def test_two_vehicles_named_is_unknown():
    subject, _ = subject_of("Is the Camry cruise control like the Accord's?", "2023 Toyota Camry")
    assert check_subject(subject, camry())[0] == "unknown"


def test_speed_is_not_mistaken_for_a_year():
    assert extract_vehicle("accelerate to at least 20 mph") is None
