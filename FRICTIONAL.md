# FRICTIONAL — Veracite (INFO 7375 capstone)

## Entry 1 — 2026-12-18 14:44 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** Starting the capstone build from my design doc v0.10 and project-film brief (PROJECT-BRIEF-v2). The plan was to record live RideReady traces and use an OpenAI judge with my API credits. I expected to just run RideReady and log its output.

**What happened / what I found difficult or checked:** The capstone allows no API key anywhere. I checked RideReady's code: it needs OpenAI for every step (text-embedding-3-small to embed the question, gpt-4o-mini to answer). The pre-fix commit 42bb7b3 does too. So I cannot run RideReady live or rerun the original Camry case. Loading the index failed at first (invalid load key) because it is a gzip-compressed pickle. Once loaded, it holds 7,491 chunks, matching the per-vehicle counts in my brief. Each chunk has year, make, model, section, page and text, but no trim field, and Tesla is stored as "Model3" with no space.

**What I did next:** Changed the data plan instead of the goal. Traces are built from real chunks in RideReady's own index. Answers are generated with claude -p (my Northeastern account, no key) and recorded so tests run with no model. The Camry case (T1) is reconstructed from the recorded observation and labeled "reconstructed, not rerun". The RAGAS baseline is replaced with a similarity-only baseline and RAGAS is marked "proposed, not run". Added two edge cases: missing trim must print "missing", never a guess, and "Model3" vs "Model 3" must not be called a mismatch. Created a separate repo for Veracite so the audit and a reader see only the build.

**What Claude or another person contributed:** Claude read my brief and the assignment, spotted that the OpenAI judge breaks the no-key rule, and proposed building traces from the index instead of running RideReady. It wrote the inspection commands; two failed (an unquoted zsh glob, then the gzip format) and were fixed. Claude suggested adding T6 for the prof's third case (right vehicle, claim not supported). I accepted the trace-based plan and the separate repo.

**What I understand now / still do not understand:** Veracite checks traces, so it does not need RideReady running at all; only the trace format matters. Still open: whether answers from claude -p fail the same ways RideReady's gpt-4o-mini answers did, and whether keyword retrieval reproduces the cross-vehicle failures without OpenAI embeddings.

**Evidence, commit, and next step:** Index check output (7,491 chunks, fields listed above). Earlier today I committed the Nov 24 project film to my course repo (ea4f7c6). Next: trace format and the no-model checks (citation resolver, vehicle check) with tests T1–T3.
