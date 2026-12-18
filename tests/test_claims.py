import json
from pathlib import Path

from veracite.citations import resolve
from veracite.claims import claims_for_trace, split_sentences


def test_strips_answer_prefix_and_source_line():
    a = "Answer: The spare should be 60 psi.\nSource: Specifications, Owner's Manual p. 586."
    claims, skipped = split_sentences(a)
    assert claims == ["The spare should be 60 psi."] and skipped == []


def test_does_not_split_on_page_abbreviation_or_decimal():
    claims, _ = split_sentences("See p. 312 for details. It takes 4.8 quarts (4.5 liters).")
    assert claims == ["See p. 312 for details.", "It takes 4.8 quarts (4.5 liters)."]


def test_still_splits_after_a_word_ending_in_p():
    # "stop." ends in "p." but is not the page abbreviation.
    claims, _ = split_sentences("Immediately stop. Then contact your dealer.")
    assert claims == ["Immediately stop.", "Then contact your dealer."]


def test_eg_and_approx_do_not_end_a_sentence():
    claims, _ = split_sentences("Use a setting, e.g. Medium. Speed must be approx. 20 mph.")
    assert claims == ["Use a setting, e.g. Medium.", "Speed must be approx. 20 mph."]


def test_first_person_filler_is_skipped_and_reported():
    claims, skipped = split_sentences(
        "The light means low oil pressure. I recommend checking with a dealer. "
        "It's important to stop the engine immediately.")
    assert claims == ["The light means low oil pressure.", "It's important to stop the engine immediately."]
    assert skipped == ["I recommend checking with a dealer."]


def test_if_and_it_are_not_mistaken_for_first_person():
    claims, skipped = split_sentences("If the light blinks, stop. It may be serious.")
    assert len(claims) == 2 and skipped == []


def test_claim_ids_are_stable():
    claims, _ = claims_for_trace({"id": "N04", "answer": "A is 1. B is 2."})
    assert [c.id for c in claims] == ["N04-c1", "N04-c2"]


def test_every_cited_real_answer_yields_at_least_one_claim():
    path = Path(__file__).parents[1] / "data/recorded/traces_v1.jsonl"
    for line in path.read_text().splitlines():
        t = json.loads(line)
        if resolve(t["answer"], t["retrieved"])[0] == "cited":
            claims, _ = claims_for_trace(t)
            assert claims, t["id"]
