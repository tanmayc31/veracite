# Verified-data attestation — Veracite

Every field and number Veracite emits, with where it comes from.
Labels: **record** (a stored file), **script-output** (computed by a script in this repo from records), **local-evidence** (a file on the author's machine, not committed), **external-source** (outside this repo), **model-inference** (a model's judgment), **your-input** (a human's judgment), **missing** (not available).

## 1. Verified vs inferred: every field Veracite emits

| Field | Label | Source |
|---|---|---|
| question, session vehicle, answer text | record | `data/recorded/traces_v1.jsonl` (RideReady output, recorded by `recording/record_traces.py`) |
| retrieved chunks: text, page, year/make/model, similarity | record | same file; similarity printed by RideReady to 2 decimals |
| claim text | script-output | `src/veracite/claims.py` over the recorded answer |
| cited page(s) | script-output | `src/veracite/citations.py` parses the answer's "Source: ... p. N" |
| citation status (valid / invalid / no_citation) | script-output | page compared with the trace's retrieved pages |
| subject (vehicle the claim is about) | script-output | `src/veracite/vehicle.py`, from the question or the session vehicle |
| vehicle check (match / mismatch / unknown) | script-output | compared with chunk metadata (record) |
| support label (supported / partial / not_supported) | **model-inference** | `claude -p`, prompt v2; raw answers stored in `data/recorded/judge_cache.jsonl` |
| judge quote | model-inference | same; then checked against the passage text |
| quote_found | script-output | substring check of the judge's quote in the passage |
| verdict, failure type | script-output | `src/veracite/verdict.py` rules; includes model-inference wherever the judge was asked |
| found_elsewhere page | model-inference + script-output | judge on other retrieved pages, quote verified |
| trim | **missing** | RideReady's index has no trim field; never guessed |
| human labels (40 held-out) | **your-input** | `data/eval/labeling/labels_tanmay.csv`, labeled blind by Tanmay |
| second-reader labels | your-input (second person) | `data/eval/labeling/labels_reader2.csv` |
| RAGAS faithfulness baseline | **missing** | proposed in the project film, not run (needs a model key) |

## 2. Every number traces

| Figure | Value | Script | Record |
|---|---|---|---|
| Real traces recorded | 28 | `recording/record_traces.py` | `data/recorded/traces_v1.jsonl` |
| Claims from cited answers | 53 | `veracite check` | `reports/audit-*.json` |
| Cited answers / invalid citations / no citation | 20 / 0 / 8 | `tests/test_citations.py` (pinned) | traces_v1 |
| Held-out / dev split | 40 / 13 (seed 7375) | `scripts/make_split.py` | `data/eval/split.json` |
| Held-out scored (after 3 splitter fragments) | 37 | `scripts/accuracy_report.py` | `reports/accuracy_heldout.json` |
| Agreement with human labels | 27 of 37 | same | same |
| Failures caught: Veracite / baseline | 5 of 7 / 0 of 7 | same | same |
| False alarms: Veracite / baseline | 7 of 30 / 0 of 30 | same | same |
| False supported (any type) | 2 of 7 (N11-c7, N19-c2) | same | same |
| Pass line: false supported on wrong-vehicle / false mismatch | 0 / 0 (rule-enforced; wrong-vehicle n = 2) | same | same |
| Second-reader agreement | 8 of 10 (Cohen's kappa 0.62) | `scripts/agreement.py` | `reports/agreement_reader2.json` |
| Break attempt | 8 of 8 held | `scripts/break_attempts.py` | `reports/break_attempts.md` |
| T1 pre-fix rerun similarities | 0.557, 0.663, 0.545 | `recording/record_prefix_retrieval.py` | `data/recorded/t1_prefix_retrieval.json` |
| Explorer page offset | +4 on 627 of 630 footers | `scripts/page_offset_check.py` | **local-evidence** (RideReady index, not committed); `reports/page_offset_explorer.md` |
| Loop cost / requests / tokens | about $1.31 balance drop; 282 requests; 17,349,538 tokens | none (read from dashboard) | **external-source**: `docs/evidence/openai-usage-2026-12-18.png` |
| Original Camry similarity 0.547 (July 2026) | 0.547 | none | **your-input**: observed, never logged; the rerun numbers above replace it |

## 3. Ethics gate

`scripts/ethics_gate.py`: privacy (no secrets in files or history, no .env / .pkl / .pdf, no file over 5 MB) and honesty (accuracy report reproduces exactly; no placeholders). Latest result: `reports/ethics_gate.md`.

## 4. Signature

The tool does not certify itself. I checked this table against the repository.

Signed: Tanmay Chandan  Date: 2026-12-21 (signed after the final commit 2b58d42; the signature line had not been saved)
