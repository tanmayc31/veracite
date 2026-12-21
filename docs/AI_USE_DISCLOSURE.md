# AI Use Disclosure

**Tool(s) used:**
- Claude (claude.ai chat, Anthropic) as a build assistant throughout
- Claude Code in headless mode (`claude -p`, my Northeastern login, no API key) as Veracite's support judge
- OpenAI gpt-4o-mini and text-embedding-3-small, only inside RideReady (the app under test), run with my own key in RideReady's own folder to record traces, with the instructor's approval; never in this repository

**Portions assisted:**
- Most code (`src/veracite/`, `scripts/`, `recording/`) and tests were drafted by Claude in chat; I ran every command, read every output and decided what to keep.
- First drafts of README, AGENTS.md, the card, the attestation, the portfolio and the FRICTIONAL entries were drafted by Claude from what had actually happened; I edited them and confirmed them.
- The 28 RideReady questions were drafted by Claude and reviewed by me.

**How used:**
- Step by step in the terminal: Claude proposed one step, I ran it and pasted the real output, and the next step depended on that output.
- Claude Code (`claude -p`) is part of the product: it judges whether a manual passage supports a claim, and its quote is checked against the text.

**What I changed:**
- Asked the instructor before assuming the no-key rule blocked RideReady; his answer changed the data from stand-in answers to real ones.
- Re-decided 14 of my labels once I separated "is the advice good" from "does the cited page say it", and kept my completeness notes.
- Confirmed or corrected each dev-review verdict; approved the judge prompt change (v2) on dev claims only.
- Rejected having Claude produce the ground-truth labels.

**What the AI could not do:**
- **Label the ground truth.** The judge is Claude, so Claude labeling the test set would be Claude grading itself. I labeled all 40 held-out claims blind, and a second person labeled 10 independently.
- **Know what the manual does not say.** Claude first told me Tesla's Autopilot includes Autosteer, from general knowledge. I doubted RideReady's Autosteer answer, and a search of the Model 3 manual text showed "Autopilot" appears in 0 chunks: RideReady (and Claude) supplied a link the source never makes.
- **See that page numbers were wrong in the real manual.** While labeling, I noticed an Explorer passage cited as p.324 has the printed footer "320". A script then confirmed RideReady's Explorer page numbers are 4 higher than the printed pages on 627 of 630 footers. Neither Veracite nor the judge can see this, because both trust the index.
- **Make close judgment calls for me.** For N11-c7 (the manual says scroll to "Vehicle", the claim says select it) I decided it is not supported; the second reader read it differently, and Veracite's judge passed it. That disagreement is reported, not resolved.
