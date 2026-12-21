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

## 20261219-201725 — veracite check (OK)
- Command: `veracite check data/constructed/break_traces.jsonl --judge live --out output/break_verdicts.jsonl`
- Commit: 868a4d7 (uncommitted changes: yes)
- Input: data/constructed/break_traces.jsonl (sha256 f37f93eca6dd, 8 traces)
- Split: all claims
- Judge: live, prompt v2, cache data/recorded/judge_cache.jsonl (89 -> 95 records)
- Gates: G1 input contract PASS (8 traces, all required fields present); G2 judge available PASS (`claude` found); G3 output contract PASS (8 claims, every verdict in the allowed set)
- Claims: 8 from 8 cited answers; 0 answers with no citation; 0 filler sentences skipped
- Verdicts: fake_citation 1, partial 1, unknown_vehicle 1, unsupported 4, wrong_vehicle 1
- Failure types: fake citation 1, right vehicle, unsupported 4, right vehicle, unsupported (scope) 1, wrong vehicle 1
- Judge answers: live 5, not judged 3
- Audit: reports/audit-20261219-201725.json

## 2026-12-19T20:24:38-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 54 files scanned
- PASS P2 no secrets in git history: 27 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 2026-12-19T21:26:11-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 54 files scanned
- PASS P2 no secrets in git history: 27 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 2026-12-19T21:27:42-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 59 files scanned
- PASS P2 no secrets in git history: 28 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 2026-12-19T21:27:42-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 59 files scanned
- PASS P2 no secrets in git history: 28 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 2026-12-20T18:04:40-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 62 files scanned
- PASS P2 no secrets in git history: 29 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 2026-12-20T18:27:57-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 64 files scanned
- PASS P2 no secrets in git history: 31 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 20261220-192146-654 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl`
- Commit: 1f97c20 (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: all claims
- Judge: recorded, prompt v2, cache data/recorded/judge_cache.jsonl (95 -> 95 records)
- Gates: G1 input contract PASS (28 traces, all required fields present); G3 output contract PASS (53 claims, every verdict in the allowed set)
- Claims: 53 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 5, partial 3, supported 34, unsupported 9, wrong_vehicle 2
- Failure types: citation points to the wrong page 5, right vehicle, unsupported 9, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: not judged 2, recorded 51
- Audit: reports/audit-20261220-192146-654.json

## 20261220-192146-716 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl`
- Commit: 1f97c20 (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: all claims
- Judge: recorded, prompt v2, cache data/recorded/judge_cache.jsonl (95 -> 95 records)
- Gates: G1 input contract PASS (28 traces, all required fields present); G3 output contract PASS (53 claims, every verdict in the allowed set)
- Claims: 53 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 5, partial 3, supported 34, unsupported 9, wrong_vehicle 2
- Failure types: citation points to the wrong page 5, right vehicle, unsupported 9, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: not judged 2, recorded 51
- Audit: reports/audit-20261220-192146-716.json

## 2026-12-20T19:22:21-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 66 files scanned
- PASS P2 no secrets in git history: 32 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 20261220-192359-074 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl`
- Commit: 7a47d77 (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: all claims
- Judge: recorded, prompt v2, cache data/recorded/judge_cache.jsonl (95 -> 95 records)
- Gates: G1 input contract PASS (28 traces, all required fields present); G3 output contract PASS (53 claims, every verdict in the allowed set)
- Claims: 53 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 5, partial 3, supported 34, unsupported 9, wrong_vehicle 2
- Failure types: citation points to the wrong page 5, right vehicle, unsupported 9, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: not judged 2, recorded 51
- Audit: reports/audit-20261220-192359-074.json

## 20261220-200627-328 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl`
- Commit: 576ed79 (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: all claims
- Judge: recorded, prompt v2, cache data/recorded/judge_cache.jsonl (95 -> 95 records)
- Gates: G1 input contract PASS (28 traces, all required fields present); G3 output contract PASS (53 claims, every verdict in the allowed set)
- Claims: 53 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 5, partial 3, supported 34, unsupported 9, wrong_vehicle 2
- Failure types: citation points to the wrong page 5, right vehicle, unsupported 9, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: not judged 2, recorded 51
- Audit: reports/audit-20261220-200627-328.json

## 2026-12-20T20:06:28-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 73 files scanned
- PASS P2 no secrets in git history: 34 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none

## 2026-12-20T20:09:42-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 77 files scanned
- PASS P2 no secrets in git history: 35 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none
- PASS H3 docs state the real test count: pytest: 64 passed

## 2026-12-20T20:09:43-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 77 files scanned
- PASS P2 no secrets in git history: 35 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none
- PASS H3 docs state the real test count: pytest: 64 passed

## 2026-12-20T20:12:22-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 78 files scanned
- PASS P2 no secrets in git history: 36 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none
- PASS H3 docs state the real test count: pytest: 64 passed

## 20261220-213014-853 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl`
- Commit: 073558f (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: all claims
- Judge: recorded, prompt v2, cache data/recorded/judge_cache.jsonl (95 -> 95 records)
- Gates: G1 input contract PASS (28 traces, all required fields present); G3 output contract PASS (53 claims, every verdict in the allowed set)
- Claims: 53 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 5, partial 3, supported 34, unsupported 9, wrong_vehicle 2
- Failure types: citation points to the wrong page 5, right vehicle, unsupported 9, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: not judged 2, recorded 51
- Audit: reports/audit-20261220-213014-853.json

## 20261220-214458-450 — veracite check (OK)
- Command: `veracite check data/recorded/traces_v1.jsonl`
- Commit: 073558f (uncommitted changes: yes)
- Input: data/recorded/traces_v1.jsonl (sha256 b60c3fb9e901, 28 traces)
- Split: all claims
- Judge: recorded, prompt v2, cache data/recorded/judge_cache.jsonl (95 -> 95 records)
- Gates: G1 input contract PASS (28 traces, all required fields present); G3 output contract PASS (53 claims, every verdict in the allowed set)
- Claims: 53 from 20 cited answers; 8 answers with no citation; 1 filler sentences skipped
- Verdicts: found_elsewhere 5, partial 3, supported 34, unsupported 9, wrong_vehicle 2
- Failure types: citation points to the wrong page 5, right vehicle, unsupported 9, right vehicle, unsupported (scope) 3, wrong vehicle 2
- Judge answers: not judged 2, recorded 51
- Audit: reports/audit-20261220-214458-450.json

## 2026-12-20T23:12:54-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 78 files scanned
- PASS P2 no secrets in git history: 37 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none
- PASS H3 docs state the real test count: pytest: 64 passed

## 2026-12-20T23:30:53-05:00 — ethics gate (PASS)
- PASS P1 no secrets in tracked files: 78 files scanned
- PASS P2 no secrets in git history: 38 commits scanned
- PASS P3 no .env / .pkl / .pdf tracked: none tracked
- PASS P4 no tracked file over 5 MB: none
- PASS H1 accuracy report reproduces exactly from committed data: byte-identical after rerun
- PASS H2 no placeholders in docs: none
- PASS H3 docs state the real test count: pytest: 64 passed
