# FRICTIONAL — Veracite (INFO 7375 capstone)

## Entry 1 — 2026-12-18 14:44 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** Starting the capstone build from my design doc v0.10 and project-film brief (PROJECT-BRIEF-v2). The plan was to record live RideReady traces and use an OpenAI judge with my API credits. I expected to just run RideReady and log its output.

**What happened / what I found difficult or checked:** The capstone allows no API key anywhere. I checked RideReady's code: it needs OpenAI for every step (text-embedding-3-small to embed the question, gpt-4o-mini to answer). The pre-fix commit 42bb7b3 does too. So I cannot run RideReady live or rerun the original Camry case. Loading the index failed at first (invalid load key) because it is a gzip-compressed pickle. Once loaded, it holds 7,491 chunks, matching the per-vehicle counts in my brief. Each chunk has year, make, model, section, page and text, but no trim field, and Tesla is stored as "Model3" with no space.

**What I did next:** Changed the data plan instead of the goal. Traces are built from real chunks in RideReady's own index. Answers are generated with claude -p (my Northeastern account, no key) and recorded so tests run with no model. The Camry case (T1) is reconstructed from the recorded observation and labeled "reconstructed, not rerun". The RAGAS baseline is replaced with a similarity-only baseline and RAGAS is marked "proposed, not run". Added two edge cases: missing trim must print "missing", never a guess, and "Model3" vs "Model 3" must not be called a mismatch. Created a separate repo for Veracite so the audit and a reader see only the build.

**What Claude or another person contributed:** Claude read my brief and the assignment, spotted that the OpenAI judge breaks the no-key rule, and proposed building traces from the index instead of running RideReady. It wrote the inspection commands; two failed (an unquoted zsh glob, then the gzip format) and were fixed. Claude suggested adding T6 for the prof's third case (right vehicle, claim not supported). I accepted the trace-based plan and the separate repo.

**What I understand now / still do not understand:** Veracite checks traces, so it does not need RideReady running at all; only the trace format matters. Still open: whether answers from claude -p fail the same ways RideReady's gpt-4o-mini answers did, and whether keyword retrieval reproduces the cross-vehicle failures without OpenAI embeddings.

**Evidence, commit, and next step:** Index check output (7,491 chunks, fields listed above). Earlier today I committed the Nov 24 project film to my course repo (ea4f7c6). Next: trace format and the no-model checks (citation resolver, vehicle check) with tests T1–T3.

## Entry 2 — 2026-12-18 15:04 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** Entry 1 assumed the no-key rule meant I could not run RideReady at all. Rather than build the whole project on that assumption, I checked it. At 14:55 I emailed Prof. Brown asking whether I could run RideReady in its own folder with my own OpenAI key, kept out of the Veracite repo, just to record real traces. I expected a no, so I had already planned the claude -p fallback.

**What happened / what I found difficult or checked:** He replied the same afternoon: "Yes, you can do that." So the rule is about keys in the project I submit, not about the app my data comes from.

**What I did next:** Switched back to real data. Traces come from RideReady itself (real gpt-4o-mini answers, real retrieval, real similarity scores), and T1 will be rerun on the pre-fix commit 42bb7b3 instead of reconstructed. What stays the same: my OpenAI key lives only in RideReady's own .env, never in this repo or its history; Veracite's judge is still claude -p; Veracite's tests still run with no model, from recorded traces. I left entry 1 unchanged because it is an accurate record of what I knew at the time.

**What Claude or another person contributed:** Prof. Brown answered the rule question. Claude suggested asking him, drafted the email, and suggested including the fallback plan so he could answer in one line. I sent it from my own account.

**What I understand now / still do not understand:** Checking one assumption changed the data from stand-in answers to real ones. Still open: whether my OpenAI key and credits still work, and whether the pre-fix commit runs cleanly today.

**Evidence, commit, and next step:** Email to Prof. Brown at 14:55 and his reply. Entry 1 is commit fc84cb3. Next: check the OpenAI key and credits in RideReady's folder, without printing the key.

## Entry 3 — 2026-12-18 15:43 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** I wanted to rerun my original RideReady failure (a Ford F-150 question matching a Toyota Camry chunk at 0.547) on the pre-fix commit 42bb7b3, so T1 rests on a logged number. I expected to find the original question in my notes.

**What happened / what I found difficult or checked:** The 0.547 was never logged; my Week 1 FACTCHECK already marks it "author-supplied, unverified", and no file holds the exact question. I also found my Week 1 narration said retrieval scored the question against "all five manuals". RideReady's git log shows the five manuals were added Aug 4 (6f6f27f), a week after the fix (5d6e68e, Jul 28), so at the time only 3 Camry chunks existed. My Nov project-film brief already had the correct version; the Week 1 line was wrong. I was worried saying "not logged" would look like I made the number up. I decided a logged rerun protects the claim better than repeating an unlogged number.

**What I did next:** Wrote recording/record_prefix_retrieval.py. It runs inside RideReady's pre-fix folder with RideReady's own .env, refuses to run on any commit except 42bb7b3, and saves scores, vehicle, section and page (no manual text). Three F-150 questions are reconstructions, labeled as such; three controls are copied from RideReady's own test loop. Result: the index holds 3 chunks, all 2023 Toyota Camry. The F-150 questions scored 0.557, 0.663 and 0.545 against Camry pages 312, 532 and 528, all above the 0.25 floor. The controls scored 0.655, 0.741 and 0.597.

**What Claude or another person contributed:** Claude found the "all five manuals" mismatch by comparing my Week 1 files with the git log, and wrote the recording script with the commit check. I decided to report the July value as an unlogged observation and the rerun as the measured result.

**What I understand now / still do not understand:** Naming a different vehicle only lowered similarity by about 0.08 to 0.10 compared with the controls, so similarity alone cannot separate an F-150 question from a Camry page. This is the case Veracite's vehicle check exists for. Still open: these are 3 reconstructed questions, not the original one, and one embedding model.

**Evidence, commit, and next step:** data/recorded/t1_prefix_retrieval.json and its .stdout.txt; recording/record_prefix_retrieval.py. Next: record full RideReady traces (questions, retrieved chunks, answers) for the checker.

## Entry 4 — 2026-12-18 16:42 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** Wrote recording/record_traces.py to save full RideReady traces (question, session vehicle, retrieved chunks, answer) for 28 questions Claude drafted and I reviewed: 20 normal, 5 cross-vehicle, 3 out-of-manual. Following the assignment's "run five before a thousand" advice, I piloted 3 questions first (N02, X01, O01). I expected clean traces and roughly a cent per question.

**What happened / what I found difficult or checked:** Pilot 1 looked fine in the terminal, but when I inspected N02 the parser had put all three retrieved chunks into one field, and parse_warning did not fire because it only checked for zero matches. Pilot 2, after the parser fix, crashed on X01 (F-150 question in an Explorer session): RideReady's agent kept re-searching and hit gpt-4o-mini's 128k-token limit. My balance dropped from 4.48 to 3.17 dollars. The OpenAI dashboard showed 282 requests and 17,349,538 tokens for the week, almost all from that one question, and 1 API error (the overflow). I did not expect one question to cost over 100 times a normal one; each loop step resends the whole growing conversation. In pilot 3, X01 answered in 4 tool calls, so the loop happened in 1 of 3 runs.

**What I did next:** Fixed the parser so single-line fields cannot run past their line, and parse_warning now fires when fewer candidates parse than the output contains. Added a recorder guard that stops a question after 10 tool calls (status loop_guard), records crashes as status error and keeps going, and keeps partial messages. RideReady's own code is still unchanged. Saved the usage dashboard as docs/evidence/openai-usage-2026-12-18.png. Kept the broken pilot files in the repo as evidence instead of deleting them.

**What Claude or another person contributed:** Claude wrote the recorder, the parser fix and the guard. Its first parser had the bug, which I caught by asking to see the full N02 trace before recording all 28. Claude explained the cost as a growing resend of the conversation; I checked that against the dashboard rather than accepting it.

**What I understand now / still do not understand:** A trace that looks fine in a summary line can be wrong inside, so I check one full record before scaling up. A cross-vehicle question is not just a wrong-citation risk: it can loop and cost money. Also, N02 showed a real scope problem: the answer says 35 psi "for your vehicle" citing p.588, but p.586 lists 33 psi for a different tire size, so the claim drops a trim condition. Still open: why X01 loops only sometimes at temperature 0, and how often other cross-vehicle questions loop.

**Evidence, commit, and next step:** Commits 13841ec (recorder and pilots), 4ecc18d (guard), 6abfda9 (pilot 3 and screenshot). Files data/recorded/traces_pilot*.jsonl. Next: record all 28 questions with the guard on.

## Entry 5 — 2026-12-18 16:58 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** Recorded all 28 questions with the guard on (traces_v1), then built the two checks that need no model: the citation resolver and the vehicle check. Before the full run I expected the cross-vehicle questions to produce most of the wrong-vehicle citations, and RideReady to sometimes cite a page it never retrieved.

**What happened / what I found difficult or checked:** The 28-question run plus pilot 3 cost about 5 cents (balance 3.17 to 3.12), against 1.31 dollars for the one unguarded loop. My second expectation was wrong: all 20 answers that cite a page cite a page RideReady actually retrieved (0 invalid), and all 3 out-of-manual questions declined without a citation. So a fake-citation test (T3) has to use a constructed trace. Most cross-vehicle questions also declined; the one real wrong-vehicle answer is X04, which answers a Model Y question with Model 3 frunk steps and calls it "your Tesla Model Y". N15, a normal question (Elantra clock), hit the loop guard, so loops are not only a cross-vehicle problem. N02 said 35 psi in the pilot and 33 psi in this run; both numbers are in the manual for different tire sizes. Before writing the citation parser I listed every citation in the 28 answers: one format throughout, and many sections are just "General", so I used the page as the key.

**What I did next:** citations.py returns valid, invalid or no_citation per cited page. vehicle.py takes the vehicle named in the question (or the session vehicle if none), compares make, model and year with the chunk metadata, and returns match, mismatch with the reason, or unknown when metadata is missing or two vehicles are named; it never returns match by default. "Model3" and "Model 3" normalize to the same model. Tests use recorded data where possible: T1 on the three pre-fix rerun rows, T2 on X01's real Explorer chunks, X04, X05 (2020 vs 2024 Elantra), and a test that pins the real summary of 20 cited, 0 invalid, 8 with no citation. 19 tests pass.

**What Claude or another person contributed:** Claude wrote both modules and the tests. I decided to test against recorded traces instead of only hand-made examples, and I accepted the known limit that vehicle.py only recognizes models in its catalog.

**What I understand now / still do not understand:** In these 28 traces RideReady's citation failures are about the subject and scope of a real page, not fabricated pages. That shifts where Veracite's value is: the vehicle check and the support check, not page existence. Still open: whether a model judge can tell "number is on the page" from "number is on the page but for a different tire size", which is the N02 case.

**Evidence, commit, and next step:** f1f3e95 (traces_v1), 0066dc9 (citation resolver), 486231d (vehicle check); .venv/bin/pytest -q shows 19 passed. Next: the support judge through claude -p with recorded responses, then T4, T5 and T6.

## Entry 6 — 2026-12-18 18:03 EST

**Date:** 2026-12-18, written the same day.

**What I tried and expected:** Froze the held-out split first (40 held-out, 13 dev, seed 7375, committed in 5e894eb before any judge call on real claims). Then ran the live judge (claude -p, prompt v1) on the 13 dev claims only and reviewed every claim it did not mark supported. I expected the judge to be the weak part.

**What happened / what I found difficult or checked:** v1 gave 9 supported, 2 unsupported, 1 partial, 1 found_elsewhere. My first reaction to N06-c2 and N14-c3 was that the advice was fine, so why flag it; I was judging whether the advice is good, not whether the cited page says it. Once I applied the rule "does the cited page say this?", I agreed with both. For N20-c3 ("How do I engage Autopilot?") I doubted the Autosteer answer, so I searched the Model 3 manual text in the index: "Autopilot" appears in 0 chunks and "Autosteer" in 93. RideReady wrote "Autopilot (Autosteer)" as if they were the same; the manual never makes that link. Claude had first told me Autopilot includes Autosteer from its own general knowledge, and it corrected that once the manual search showed 0 mentions. For N06-c4 ("drive carefully until you can check the tires") we judged from p.98 alone, which says stop in a safe place, and called it a contradiction. After the prompt change, Veracite found it supported on p.618, which does say "Drive carefully... Stop your vehicle in a safe place", so our human read was incomplete. N06-c2 (tire pressure on a door label) stayed unsupported even though the judge said supported on p.618 in both prompt versions: p.618 is two overlapping chunks, the quote crossed the seam, and my quote check missed it. That was a false unsupported caused by Veracite's code, not the judge.

**What I did next:** Prompt v2 (e03bbe3): partial only for a dropped condition; a contradiction or an added fact is not_supported. Fixed the seam bug by merging overlapping chunks of a page and added a test (bbd340a); found-elsewhere verdicts now keep the judge's quote and reason. Final dev result: 9 supported, 3 found_elsewhere, 1 unsupported. The prompt is frozen at v2 before the held-out run.

**What Claude or another person contributed:** Claude built the dev-run tooling, proposed prompt v2 and found the seam bug once I asked why N06-c2 failed. Two of Claude's reads were wrong (Autopilot includes Autosteer; N06-c4 is a contradiction) and were corrected by evidence. My doubts about the Autopilot answer and the "two answers" in N06 led to both checks. I confirmed each final verdict.

**What I understand now / still do not understand:** Unsupported is not the same as false: a claim can be good advice and still not be on the cited page. Three of 13 dev claims are true facts cited to the wrong page, because RideReady writes one Source line per answer while building it from several chunks. A claim-by-claim check cannot see a terminology bridge the manual never makes, like Autopilot to Autosteer. Still open: how the judge does on the 40 held-out claims, which I will label myself before seeing its answers.

**Evidence, commit, and next step:** fe3b88b (split option), e03bbe3 (prompt v2), bbd340a (seam fix), 76ebd7c (judge cache, RUN_LOG, audits). Next: label the 40 held-out claims blind, get the second reader's labels on a subset, then run the judge on held-out.

## Entry 7 — 2026-12-19 21:27 EST

**Date:** 2026-12-19, written the same day.

**What I tried and expected:** Labeled the 40 held-out claims myself, blind, from sheets with no verdicts (the judge had not run on held-out yet). I expected it to be quick: read the claim, read the page, pick a label.

**What happened / what I found difficult or checked:** My first pass mixed two questions: whether the answer was complete or on-topic, and whether the cited page says the sentence. I re-decided 14 labels using only the second question, and kept my completeness notes because they show something Veracite does not check. Three "claims" were fragments ("Steps: 1.", "2.", "3."), so I found two claim-splitter bugs (numbered lists, sentences ending inside quotes). N11-c7 was a close call: the page says scroll to "Vehicle", the claim says select it; I labeled it not supported. Reading the N11 passage I also noticed the footer says page 320 while RideReady cites p.324; a script over the whole Explorer manual found the offset is +4 on 627 of 630 footers. Labels were committed (8236fb3) before the judge ran on held-out.

**What I did next:** Ran the judge on held-out and built the accuracy report: Veracite agreed with me on 27 of 37 scored claims, caught 5 of 7 failures (the similarity baseline caught 0 of 7), raised 7 false alarms on 30 supported claims, and passed 2 failures as supported (N11-c7, N19-c2). Ran 8 constructed attacks; all held, including a prompt injection in the manual text. Recorded the splitter bugs as strict xfail tests instead of fixing them, because a fix would renumber the frozen held-out claims. Added the ethics gate, the attestation (signed), AGENTS.md, the human card, the README and the honest run.

**What Claude or another person contributed:** Claude wrote the sheets, scripts and documents. I did all 40 labels; Claude did not suggest labels, only re-explained the rule when I asked. The page-number and splitter findings came from my reading of the sheet. I asked Claude to label instead and it declined, because the judge is Claude and it would be grading itself.

**What I understand now / still do not understand:** The held-out numbers are better than the similarity rule but not clean: 2 misses and 7 false alarms in 37. The 8 of 8 break result matters less than the real misses, because I designed those attacks. Still open: the second reader's agreement, and whether my close calls would hold up with another labeler.

**Evidence, commit, and next step:** 2557ac8 (blank sheets), 8236fb3 (labels), 868a4d7 (accuracy report), c54e9fb (break attempt), 48c6a1e (splitter xfail, page check), d38dee9 (AGENTS.md, card, attestation). Next: second reader, Frictional audit, PR, portfolio, video.

## Entry 8 — 2026-12-20 20:12 EST

**Date:** 2026-12-20, written the same day.

**What I tried and expected:** Ran the instructor's Frictional audit, then checked everything from a fresh GitHub clone before recording the video. I expected the audit to find gaps in the docs, and the fresh clone to just work.

**What happened / what I found difficult or checked:** The audit listed two small next steps (a LICENSE and a README Install section), which I fixed. With --run, setup passed in a clean python:3.12-slim container, but run and test were never executed: the receipt says stopped: network-not-off, because the audit could not confirm the network was off on my Docker. So I ran the same README commands in the same image myself and saved the output (reports/clean_container_run.txt). The full check from a fresh clone passed every step, but its output showed three runs writing the same audit file: run ids only went down to the second, so runs in the same second overwrote each other's audit. I also realized that a non-car RAG app would get unknown_vehicle on every claim, so nothing could ever be supported. When I looked at the first HTML report, the key result was hard to see and it looked plain. The second reader agreed with me on 8 of 10 claims (Cohen's kappa 0.62); both disagreements were my closest calls (N11-c7 and N20-c1), and N11-c7 is also one of Veracite's two misses.

**What I did next:** Added milliseconds to run ids with a test; added --no-subject-check and docs/TRACE_FORMAT.md so other RAG apps can use it; built veracite report (a self-contained HTML review report) and redesigned it around headline numbers after my feedback; scored the second reader with scripts/agreement.py and updated the README, portfolio and attestation from the computed figures; wrote the AI Use Disclosure; added ethics-gate check H3 so the docs' test count can never drift from the real one.

**What Claude or another person contributed:** The second reader labeled 10 claims independently. Claude wrote the fixes, the report and the scripts, and caught the audit-file collision in the verification table. I chose what the report should emphasize, asked for the any-RAG question to be answered, and reviewed the disclosure.

**What I understand now / still do not understand:** An audit that cannot run the tests is not the same as tests that fail, and I should report it that way. The claims that are hard for two people are the same ones that are hard for the judge. Still open: the labeling license question for the course (I used MIT for the code and excluded the manual excerpts).

**Evidence, commit, and next step:** c892ae8 (audit fixes), 058be23 (run spec), 1f97c20 (container evidence, portfolio), 7a47d77 (audit-id fix, any-RAG mode), 576ed79 (HTML report), 42638a4 (second reader), e9824cf (disclosure, H3). Next: pull request, video, submission.
