# Veracite — human card

## Purpose

For someone running a RAG assistant with citations: check whether each claim is backed by the page it cites, and say which kind of failure it is when it is not. Built and evaluated on RideReady, a car-manual assistant over five owner's manuals.

## What it can verify

- whether the cited page is among the pages the app actually retrieved (fake citation)
- whether the cited page is about the vehicle the claim is about (make, model, year), with no model involved
- whether the cited text supports the claim, as a model judgment with a quote that is checked against the text
- whether a claim unsupported where cited is supported on another retrieved page (wrong page cited)

## What it cannot verify

- whether advice is good or complete; it only checks "does the cited page say this"
- trim: the index has no trim field
- page numbers against the printed manual: it trusts the index (Explorer pages are 4 off, see failure modes)
- terms the manual never uses: "Autopilot" appears in 0 Model 3 chunks; RideReady equated it with Autosteer
- anything outside the retrieved chunks

## Dependencies

Python 3.10+, `pytest` for tests. The live judge needs Claude Code signed in (`claude -p`); nothing else uses a model. No API key anywhere.

## Annotated commands

    .venv/bin/pytest -q                                         # 64 tests; 2 known splitter bugs marked xfail
    .venv/bin/python scripts/ethics_gate.py                     # privacy + honesty gate; must PASS first
    .venv/bin/veracite check data/recorded/traces_v1.jsonl      # no model: replays recorded judge answers
    .venv/bin/veracite check FILE --judge live --split dev      # live claude -p; dev claims only
    .venv/bin/veracite check FILE --no-subject-check            # any RAG app: skip the vehicle rule (format: docs/TRACE_FORMAT.md)
    .venv/bin/veracite show --id N06                            # claim vs passage, facts line, judge quote
    .venv/bin/python scripts/accuracy_report.py                 # held-out: human labels vs Veracite vs baseline

## What it produces

Per claim: citation status, vehicle check with reason, judge label with quote, verdict and failure type. Per run: an audit JSON with gate results and counts, and a RUN_LOG entry.

## Failure modes

| # | Failure mode | What happens | How you notice | Evidence |
|---|---|---|---|---|
| 1 | **Drift** | The judge model behind `claude -p` changes, or the prompt is edited, so recorded answers no longer match live behavior; RideReady's model can drift too (N02 said 35 psi, then 33 psi, for the same question) | prompt version is part of the cache key; rerun `--split dev` and compare with `reports/` | judge_cache has v1 and v2 answers; N02 in traces_pilot vs traces_v1 |
| 2 | **Contract violation** | input traces lack required fields, or a verdict outside the allowed set appears | G1 exits 2 with no output; G3 exits 3 | `tests/test_cli.py` gate tests |
| 3 | Judge passes an unsupported claim | 2 of 7 human-labeled failures came out `supported` | held-out disagreements | N11-c7 ("select" vs "scroll to"), N19-c2 |
| 4 | False alarms | 7 of 30 human-supported claims flagged | held-out disagreements | `reports/accuracy_heldout.md` |
| 5 | Claim splitter errors | numbered lists split into fragments; sentences ending inside quotes not split | strict xfail tests | N11-c2/c4/c6, N11-c1 |
| 6 | Page numbers trusted | citations can be correct in the index and wrong in the printed manual | only an external check finds it | Explorer: +4 on 627 of 630 footers |
| 7 | Terminology the source never uses | a claim's term (Autopilot) is mapped to another (Autosteer) by the app; claim-by-claim checks miss it | human reading | 0 "Autopilot" chunks in the Model 3 manual |
| 8 | Vehicle catalog limits | a model name not in the catalog is invisible, so the session vehicle is assumed | review `CATALOG` in vehicle.py | known limit |
| 9 | Wrong-vehicle evidence is thin | the pass-line item rests on 2 real claims from one answer and is rule-enforced | n in the report | X04 |
| 10 | One citation per answer | the app cites one page for facts drawn from several | `found_elsewhere` verdicts | N06-c2, N06-c4, N20-c3 |
| 11 | Upstream loops and cost | the app can loop on a question until it overflows | recorder guard (10 tool calls) | one question cost about $1.31 and 282 requests; screenshot in docs/evidence |
| 12 | Subject check turned off | with `--no-subject-check`, a wrong-subject citation is no longer caught by rule; only the judge stands between it and `supported` | `subject_check: skipped` in every verdict and `"subject_check": "off"` in the audit | flag added for non-car apps |
