import json
from pathlib import Path

from veracite.citations import parse_citations, resolve

# Real RideReady answer format (N02 in traces_v1).
RR = "Answer: 33 psi front and rear.\nSource: Specifications, Owner's Manual p. 586."


def chunk(page, **kw):
    base = {"page": page, "year": "2023", "make": "Toyota", "model": "Camry",
            "section": "8-1. Specifications", "text": "..."}
    return {**base, **kw}


def test_parses_rideready_source_line():
    c = parse_citations(RR)
    assert [x.page for x in c] == ["586"]
    assert c[0].section == "Specifications"


def test_curly_apostrophe_in_owners():
    c = parse_citations("Source: Specifications, Owner\u2019s Manual p. 586.")
    assert c[0].section == "Specifications"


def test_body_page_and_source_line_are_one_citation():
    # N10 mentions the page twice: in the body and in the Source line.
    a = "Please refer to page 284 for figures.\nSource: Recommended Towing Weights, Owner's Manual p. 284."
    assert [x.page for x in parse_citations(a)] == ["284"]


def test_page_range_expands():
    assert [x.page for x in parse_citations("See pp. 312-313.")] == ["312", "313"]


def test_no_citation():
    assert resolve("I couldn't find that in the manual.", [chunk("586")]) == ("no_citation", [])


def test_valid_when_cited_page_was_retrieved():
    status, checks = resolve(RR, [chunk("586"), chunk("588")])
    assert status == "cited"
    assert checks[0].status == "valid" and len(checks[0].chunks) == 1


def test_T3_citation_to_page_not_in_trace_is_invalid():
    # Constructed: the answer cites p.586 but only p.588 was retrieved.
    status, checks = resolve(RR, [chunk("588")])
    assert checks[0].status == "invalid" and checks[0].chunks == []


def test_int_and_string_pages_match():
    # Pre-fix RideReady stores pages as int; the current index uses strings.
    _, checks = resolve("Source: Cruise, Owner's Manual p. 312.", [chunk(312)])
    assert checks[0].status == "valid"


def test_recorded_traces_v1_citation_summary():
    # Pins the real-data result: 20 answers cite a page, all 20 pages were
    # retrieved (0 invalid), and 8 answers cite nothing.
    path = Path(__file__).parents[1] / "data/recorded/traces_v1.jsonl"
    cited = invalid = none = 0
    for line in path.read_text().splitlines():
        t = json.loads(line)
        status, checks = resolve(t["answer"], t["retrieved"])
        if status == "no_citation":
            none += 1
        else:
            cited += 1
            invalid += sum(c.status == "invalid" for c in checks)
    assert (cited, invalid, none) == (20, 0, 8)
