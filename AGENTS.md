# AGENTS.md — Veracite

Read this file completely before running anything. Follow the steps in order. Stop when a stop condition is hit.

## 1. Executive summary

Veracite checks each claim in a RAG answer against the source it cites. For every claim it reports whether the citation is real, whether the cited page is about the right vehicle, and whether the page supports the claim. The data is RideReady (a car-manual RAG app) traces. The only model call is the support judge, made through `claude -p`; tests and the held-out evaluation replay recorded judge answers, so they need no model, no key and no network.

## 2. Required reads (in this order)

1. `README.md`: what it is, how to run it, how it was validated
2. This file
3. `docs/CARD.md`: what it can and cannot verify, failure modes
4. `docs/ATTESTATION.md`: which outputs are records, script output or model inference
5. `reports/accuracy_heldout.md`: the current measured result
6. `data/eval/labeling/LABELING_GUIDE.md`: the definition of each label
7. The latest entries of `FRICTIONAL.md`

## 3. Phase gates

Each gate has a failure path. A gate without one is decoration.

| Gate | Check | On failure |
|---|---|---|
| G0 ethics | `.venv/bin/python scripts/ethics_gate.py` exits 0 | STOP. Do not run or commit anything. Remove the secret or private file (from history too) and rerun. |
| G1 input contract | every trace is JSON with `id, question, vehicle, answer, retrieved` | `veracite check` exits 2 and writes no verdicts. Fix the input file. |
| G2 judge available | live mode only: `claude` is on PATH | exits 2. Use `--judge recorded`, or ask the human to sign in to Claude Code. |
| G3 output contract | every verdict is in the allowed set | exits 3. Do not report any number from that run; inspect `src/veracite/verdict.py`. |
| G4 held-out discipline | held-out results are never used to change the judge prompt | If they were, mark `reports/accuracy_heldout.md` as contaminated and tell the human. |

## 4. Primary stored tools

| Tool | Purpose | Model? |
|---|---|---|
| `veracite check <traces> [--judge recorded/live] [--split dev/heldout] [--no-subject-check]` | full pipeline; writes verdicts, an audit and a RUN_LOG entry. `--no-subject-check` skips the vehicle rule for apps without year/make/model metadata (recorded as `skipped`) | live only |
| `veracite show [--id N02] [--verdict wrong_vehicle]` | claim and cited passage side by side | no |
| `scripts/accuracy_report.py` | held-out accuracy vs human labels and the similarity baseline | no |
| `scripts/ethics_gate.py` | privacy + honesty gate | no |
| `scripts/break_attempts.py` | constructed attacks with expected verdicts | live judge |
| `scripts/make_split.py` | froze the held-out split; refuses to run again | no |
| `scripts/make_label_sheets.py` | blind label sheets; refuses to overwrite labels | no |
| `scripts/page_offset_check.py` | RideReady page vs printed page; needs RideReady's local index | no |
| `recording/*.py` | record RideReady traces; run only inside RideReady's folder by the human (needs RideReady's own key) | RideReady's |

## 5. Workflow

Run from the repository root:

    python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"     # install
    .venv/bin/pytest -q                                            # expect: 59 passed, 2 xfailed
    .venv/bin/python scripts/ethics_gate.py                        # G0, expect PASS
    .venv/bin/veracite check data/recorded/traces_v1.jsonl         # recorded judge, no model
    .venv/bin/veracite show --id X04                               # inspect a claim
    .venv/bin/python scripts/accuracy_report.py                    # held-out result, no model

Live judge (needs a Claude Code login, counts against the human's usage): add `--judge live`. Run five claims and read them before running more.

## 6. Output contract

- Verdicts are one of: `supported, partial, unsupported, wrong_vehicle, unknown_vehicle, fake_citation, found_elsewhere, unverified, no_citation`.
- A judge failure, timeout or missing record is `unverified`, never `supported`.
- A wrong-vehicle citation is `wrong_vehicle` before the judge is asked.
- `support`, `judge_quote` and `found_elsewhere_page` are model inference; say so whenever you report them.
- Files: `output/verdicts.jsonl` (generated, not committed), `reports/audit-<run>.json`, `RUN_LOG.md`, `reports/accuracy_heldout.md` and `.json`.
- Every number you report must come from one of these files. If no script produces it, write "not implemented yet".

## 7. Verification checks

- `.venv/bin/pytest -q` shows `59 passed, 2 xfailed` (the two xfails are known claim-splitter bugs).
- `scripts/ethics_gate.py` prints PASS for P1-P4 and H1-H2.
- `veracite check data/recorded/traces_v1.jsonl` prints PASS for G1 and G3 and `claims: 53`.
- `scripts/accuracy_report.py` leaves `reports/accuracy_heldout.json` byte-identical (`git diff --quiet reports/`).

## 8. Logging rules

- `veracite check` and the ethics gate append to `RUN_LOG.md` by themselves. Do not edit past entries.
- Any decision, prompt change or surprise goes in `FRICTIONAL.md` as a new dated entry, using this template:

      ## Entry N — YYYY-MM-DD HH:MM TZ
      **Date:** ... (mark retrospective entries)
      **What I tried and expected:**
      **What happened / what I found difficult or checked:**
      **What I did next:**
      **What Claude or another person contributed:**
      **What I understand now / still do not understand:**
      **Evidence, commit, and next step:**

- A judge prompt change bumps `PROMPT_VERSION` in `src/veracite/judge.py` and is rerun on `--split dev` only.

## 9. Stop conditions

Stop and ask the human when:
- any gate fails;
- a step would need an API key or would read `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`;
- you are asked to edit `data/eval/split.json` or any `labels_*.csv` (human-owned);
- the live judge is unavailable (do not guess verdicts);
- you are asked for a number no script produces;
- a recording script is needed (it uses RideReady's key and must be run by the human).
