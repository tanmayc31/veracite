# Veracite: catching wrong citations in a RAG assistant

*Tanmay Chandan · Northeastern University, INFO 7375 Computational Skepticism · December 2026*
*Code: github.com/tanmayc31/veracite*

## The problem

RAG assistants show citations so users can trust them. A citation looks like evidence, but often nobody checks whether the cited page actually says what the answer claims.

I built RideReady, a car-manual assistant over five real owner's manuals (7,491 indexed chunks). When I checked my own app, a Ford F-150 question had matched a Toyota Camry page above my 0.25 similarity floor. Rerunning that version of the app later, F-150 questions matched Camry pages at 0.545 to 0.663. In a tester survey (n = 7), "I trusted the citations" scored lowest of six questions. The person at risk is a driver who follows a confident answer with a real-looking page number that is about a different car, or is the wrong page.

## What I built

Veracite checks every claim in an answer against the page it cites and names the failure type:

~~~mermaid
flowchart LR
  A[RideReady trace: question, vehicle, retrieved pages, answer] --> B[Claim splitter]
  B --> C[Citation check: was the cited page retrieved?]
  C --> D[Vehicle check: same make, model, year? no model]
  D -->|mismatch| W[wrong_vehicle]
  D -->|match| E[Judge: claude -p, quote verified against the page]
  E --> F{supported?}
  F -->|yes| S[supported]
  F -->|condition dropped| P[partial]
  F -->|no| G[Search other retrieved pages]
  G -->|found| X[found_elsewhere + page]
  G -->|not found| U[unsupported / fake_citation]
~~~

- The vehicle check runs before any model call, so a wrong-vehicle citation can never be passed as supported.
- The judge's answer is checked too: its quote must appear in the page text, or the claim is not marked supported.
- Any judge failure or timeout becomes `unverified`, never `supported`.
- Python standard library only. 64 tests run from recorded judge answers with no model, no API key and no network, verified in a clean `python:3.12-slim` container.

## The measurable improvement

On 37 held-out claims that I labeled blind (labels committed before the judge saw them):

| | Veracite | RideReady's own rule (similarity >= 0.25) |
|---|---|---|
| Human-labeled citation failures caught | **5 of 7** | 0 of 7 |
| False alarms on correctly cited claims | 7 of 30 | 0 of 30 |
| Failures passed as supported | 2 of 7 | 7 of 7 |

The similarity rule trusted every citation it was given. Veracite caught most of the failures, at the cost of 7 false alarms that a person would need to review.

## What it found in my own app

- A Model Y question answered from the Model 3 manual and called "your Tesla Model Y".
- True facts cited to the wrong page, because the app writes one citation per answer while using several pages.
- Ford Explorer citations are 4 pages off the printed manual (627 of 630 page footers): the app's page numbers are PDF positions, not printed pages.
- "Autopilot" appears nowhere in the Model 3 manual text; the app quietly equated it with Autosteer.
- One cross-vehicle question looped until it overflowed the model's context, costing about $1.31 and 282 API requests. I added a guard; the next 30 questions together cost about 5 cents.

## Verified vs inferred

- **Verified by code, from records:** whether the cited page was retrieved; whether it is about the right vehicle; whether the judge's quote is really on the page.
- **Model judgment (labeled as such):** whether the page supports the claim. The judge is Claude via `claude -p`; its raw answers are stored.
- **Human judgment:** the 40 held-out labels (mine) and a second reader's labels on a 10-claim subset, where we agreed on 8 of 10 (Cohen's kappa 0.62).
- **Not available:** trim (not in the index). Every number on this page comes from a script in the repository; `docs/ATTESTATION.md` maps each one to its source, and an ethics gate fails if the accuracy report's numbers change.

## Failure modes and the limit it cannot verify

- 2 of 7 failures still pass as supported (for example "select Vehicle" where the manual says "scroll to Vehicle").
- 7 of 30 correct claims get flagged.
- The claim splitter breaks numbered lists into fragments (recorded as failing tests, not hidden).
- The wrong-vehicle result rests on 2 real claims from one answer and is enforced by a rule, not measured on many cases.
- **The limit it cannot verify:** whether a citation sends the reader to the right place in the real document. Veracite trusts the index's page numbers; I found the 4-page Explorer offset only by reading a page footer myself.

## How I worked

- I froze a held-out split before any model judged a real claim, labeled it blind, and changed the judge prompt once, on development claims only.
- Reviewing the development claims found a bug in my own code (a quote crossing a chunk seam was missed), which I fixed with a test.
- Every step is in a dated log (`FRICTIONAL.md`) and the commit history.

## Demo

- Video walkthrough with a live terminal run: https://youtu.be/8Pfvl09EtT4
- Pull request with the full change and its description: https://github.com/tanmayc31/veracite/pull/1
- Review report: `reports/review_report.html` in the repository

From a fresh clone:

    python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
    .venv/bin/pytest -q
    .venv/bin/veracite check data/recorded/traces_v1.jsonl
    .venv/bin/veracite show --id X04

The last command shows the Model Y claim beside the Model 3 page it cited, and the reason it was flagged.
