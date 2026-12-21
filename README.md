# Veracite

**What it is.** Veracite checks each claim in a RAG answer against the page it cites, and says whether the citation is real, whether the page is about the right vehicle, and whether the page supports the claim. It is built on traces from RideReady, a car-manual assistant over five owner's manuals.

**Headline result (held-out, n = 37 claims, labeled blind by a human):** Veracite caught 5 of 7 human-labeled failures; RideReady's own similarity rule caught 0 of 7. Cost: 7 false alarms on 30 supported claims, and 2 failures passed as supported. Details: `reports/accuracy_heldout.md`.

**Demo video (3-6 min, includes an uncut live terminal run):** https://youtu.be/3dAedJgKGx8  
**Pull request:** https://github.com/tanmayc31/veracite/pull/1  
**Review report:** `reports/review_report.html` (download and open in a browser)

## How it works

~~~mermaid
flowchart LR
  A[Trace: question, vehicle, retrieved pages, answer] --> B[Claim splitter]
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

Other RAG apps: export traces in the format in `docs/TRACE_FORMAT.md` and add `--no-subject-check` if your chunks have no vehicle metadata.

## 1. How to run it

### Install

From a fresh clone (Python 3.10+):

    git clone https://github.com/tanmayc31/veracite && cd veracite
    python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"

### Usage

    .venv/bin/pytest -q                                          # 64 passed, 2 xfailed (known splitter bugs)
    .venv/bin/python scripts/ethics_gate.py                      # privacy + honesty gate
    .venv/bin/veracite check data/recorded/traces_v1.jsonl       # full pipeline, recorded judge
    .venv/bin/veracite show --id X04                             # claim and cited passage side by side
    .venv/bin/python scripts/accuracy_report.py                  # held-out evaluation

**What needs a model or internet:** only `veracite check ... --judge live` (calls `claude -p`; needs Claude Code signed in, no API key) and the scripts in `recording/` (they run RideReady, which needs RideReady's own OpenAI key in RideReady's own folder, with the instructor's approval; never in this repo). Everything else, including all tests and the evaluation, replays recorded answers with no model, no key and no network.

## 2. How it was validated

| Check | Result | Reproduce |
|---|---|---|
| Unit and rule tests (T1-T6 from the project plan, gates, judge parsing, seam merge) | 64 passed, 2 known bugs xfail | `.venv/bin/pytest -q` |
| Held-out accuracy vs blind human labels | agrees on 27 of 37; failures caught 5 of 7; false alarms 7 of 30 | `scripts/accuracy_report.py` -> `reports/accuracy_heldout.md` |
| Baseline: RideReady's rule "cited page similarity >= 0.25" | caught 0 of 7 failures | same report |
| Pass line from the plan (0 false supported on wrong-vehicle, at most 2 false mismatch) | 0 and 0: met, but wrong-vehicle n = 2 and rule-enforced | same report |
| Break attempt: 8 constructed attacks (prompt injection, unit swap, negation flip, ...) | 8 of 8 held | `scripts/break_attempts.py` -> `reports/break_attempts.md` |
| Second human reader on 10 held-out claims | agreed on 8 of 10 (Cohen's kappa 0.62) | `scripts/agreement.py` -> `reports/agreement_reader2.md` |
| T1: original RideReady failure rerun on pre-fix commit 42bb7b3 | F-150 questions matched Camry pages at 0.545-0.663, above the 0.25 floor | `data/recorded/t1_prefix_retrieval.json` |
| Privacy + honesty gate | PASS | `reports/ethics_gate.md` |
| Clean Linux container (python:3.12-slim), README commands | install OK, tests pass, `veracite check` OK, no API key in env | `reports/clean_container_run.txt` |
| Frictional audit `--run` | setup passed; run and test were not executed: the audit stopped with `network-not-off` (its network check failed on this machine's Docker), so the same commands were run in the container manually (row above) | Frictional report, not committed |

Every figure and its source: `docs/ATTESTATION.md`. Real run output: `docs/HONEST_RUN.md`.

## 3. What it found in RideReady

- **Wrong vehicle:** a Model Y question answered from the Model 3 manual and called "your Tesla Model Y" (X04).
- **Wrong page cited:** RideReady writes one Source line per answer while using several pages; true facts get cited to the wrong page (N06, N20).
- **Page numbers off:** for the Explorer, RideReady's page numbers are 4 higher than the printed pages (627 of 630 footers).
- **A term the manual never uses:** "Autopilot" is in 0 Model 3 chunks; RideReady equated it with Autosteer.
- **Loops:** one cross-vehicle question looped to a context overflow and cost about $1.31 and 282 requests.

## 4. Why these decisions

- **Claim-level, per-citation checking** instead of one faithfulness score per answer (as RAGAS does), because the failures above are about which page and which vehicle, not overall faithfulness. RAGAS was planned as a baseline but not run: it needs a model key.
- **Vehicle check with no model, run before the judge,** so a wrong-vehicle citation can never be passed as supported, whatever the judge says.
- **Judge through `claude -p`, its quote checked against the text,** so a model judgment is never trusted without a match in the source. Any judge failure becomes `unverified`, never `supported`.
- **Recorded judge answers** so the evaluation reproduces with no model; the ethics gate fails if the report's numbers change.
- **Held-out split frozen before any judge call, labels committed before the judge ran on held-out,** so the evaluation cannot be tuned to the answer key. The judge prompt was changed once, on dev claims only (v1 to v2).
- **Rejected:** an OpenAI judge (no keys allowed), SQLite storage (JSON is enough at this size), and fixing the claim splitter mid-evaluation (it would renumber the frozen held-out claims; the bugs are recorded as xfail tests instead).

The full dated record: `FRICTIONAL.md`. Run history: `RUN_LOG.md`. For AI agents: `AGENTS.md`. For people: `docs/CARD.md`.

## Limits

One main labeler (a second reader agreed on 8 of 10 (Cohen's kappa 0.62) on a subset), 37 scored claims, one domain and five manuals, one judge model. Source text comes from PDF extraction, which flattens tables. Manual excerpts in `data/` are short passages kept for checking; the full manuals and RideReady's index are not in this repository.
