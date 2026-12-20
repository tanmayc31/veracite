# RUN_LOG — Veracite

One entry per run, written by `veracite check`. Newest last.

## 20261218-171220 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl --judge live --split dev`
- Commit: fe3b88b (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: dev
- Judge: live, prompt v1, cache data/recorded/judge_cache.jsonl (0 -> 16 records)
- Gates: G1 input contract PASS (28 traces, all required fields present; split dev: 13 claim ids); G2 judge available PASS (`claude` found); G3 output contract PASS (13 claims, every verdict in the allowed set)
- Claims: 13 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 1, partial 1, supported 9, unsupported 2
- Failure types: citation points to the wrong page 1, right vehicle, unsupported 2, right vehicle, unsupported (scope) 1
- Judge answers: live 13
- Audit: reports/audit-20261218-171220.json

## 20261218-172959 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl --judge live --split dev`
- Commit: e03bbe3 (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: dev
- Judge: live, prompt v2, cache data/recorded/judge_cache.jsonl (16 -> 33 records)
- Gates: G1 input contract PASS (28 traces, all required fields present; split dev: 13 claim ids); G2 judge available PASS (`claude` found); G3 output contract PASS (13 claims, every verdict in the allowed set)
- Claims: 13 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 2, supported 9, unsupported 2
- Failure types: citation points to the wrong page 2, right vehicle, unsupported 2
- Judge answers: live 13
- Audit: reports/audit-20261218-172959.json

## 20261218-175226 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl --judge live --split dev`
- Commit: bbd340a (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: dev
- Judge: live, prompt v2, cache data/recorded/judge_cache.jsonl (33 -> 37 records)
- Gates: G1 input contract PASS (28 traces, all required fields present; split dev: 13 claim ids); G2 judge available PASS (`claude` found); G3 output contract PASS (13 claims, every verdict in the allowed set)
- Claims: 13 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 3, supported 9, unsupported 1
- Failure types: citation points to the wrong page 3, right vehicle, unsupported 1
- Judge answers: live 2, recorded 11
- Audit: reports/audit-20261218-175226.json

## 20261219-201052 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl --judge live --split heldout`
- Commit: 8236fb3 (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: heldout
- Judge: live, prompt v2, cache data/recorded/judge_cache.jsonl (37 -> 89 records)
- Gates: G1 input contract PASS (28 traces, all required fields present; split heldout: 40 claim ids); G2 judge available PASS (`claude` found); G3 output contract PASS (40 claims, every verdict in the allowed set)
- Claims: 40 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 2, partial 3, supported 25, unsupported 8, wrong_vehicle 2
- Failure types: citation points to the wrong page 2, right vehicle, unsupported 8, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: live 38, not judged 2
- Audit: reports/audit-20261219-201052.json
