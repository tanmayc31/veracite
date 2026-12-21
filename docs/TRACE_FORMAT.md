# Trace format: using Veracite on your own RAG app

Veracite reads one JSON object per line (JSONL). Each line is one question your app answered.

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | unique id for the answer, e.g. `Q017` |
| `question` | yes | what the user asked |
| `vehicle` | yes (may be `""`) | the session subject; for RideReady, the selected car, e.g. `2023 Toyota Camry` |
| `answer` | yes (may be `null`) | the app's answer text, including its citation |
| `retrieved` | yes (may be `[]`) | every chunk the app retrieved for this answer |

Each item in `retrieved`:

| Field | Required | Meaning |
|---|---|---|
| `page` | yes | the page the chunk comes from (string or number) |
| `text` | yes | the chunk text, exactly as the app saw it |
| `year`, `make`, `model` | for the vehicle check | subject metadata; without it, use `--no-subject-check` |
| `section` | no | shown in reports only |
| `similarity` | no | used only by the baseline in `scripts/accuracy_report.py` |

## Citation format

Veracite finds cited pages written as `p. 312`, `page 312` or `pp. 312-313`, for example RideReady's `Source: Specifications, Owner's Manual p. 586.` An app that cites differently (URLs, document ids) needs its citations rewritten into one of these forms, or a change to `src/veracite/citations.py`.

## What is specific to RideReady

- The vehicle check (`src/veracite/vehicle.py`) knows car makes and models; for any other domain use `--no-subject-check`, which records `subject_check: skipped` on every verdict.
- The claim splitter is tuned to English prose; numbered lists split badly (known bug, recorded as a failing test).

## Minimal example (one line, wrapped here for reading)

    {"id": "Q1", "question": "What is the spare tire pressure?", "vehicle": "2023 Toyota Camry",
     "answer": "Answer: 60 psi.\nSource: Specifications, Owner's Manual p. 586.",
     "retrieved": [{"page": "586", "text": "Spare: 60 psi (420 kPa)", "year": "2023", "make": "Toyota", "model": "Camry"}]}

Run it:

    .venv/bin/veracite check my_traces.jsonl --judge live      # needs Claude Code signed in
    .venv/bin/veracite show
