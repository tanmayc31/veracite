"""Record pre-fix RideReady retrieval scores for test T1.

Runs INSIDE RideReady's pre-fix worktree (commit 42bb7b3), using RideReady's
own code and its own .env. This script contains no API key and never loads
one: RideReady's manual_data module does that itself. Prof. Brown approved
recording RideReady traces with my own key, kept out of this repo (2026-12-18).
Veracite's code and tests never run this script.

Usage, from the rideready-prefix folder:
    ../rideready/venv/bin/python <veracite>/recording/record_prefix_retrieval.py OUT.json
"""
import datetime
import json
import os
import subprocess
import sys

sys.path.insert(0, os.getcwd())
import manual_data  # RideReady's own retrieval layer (pre-fix version)

EXPECTED_COMMIT = "42bb7b3"
FLOOR = 0.25  # RideReady agent.py: `if top_score < 0.25`

QUESTIONS = [
    # The original Ford question's wording and its 0.547 score were never
    # logged (Week 1 FACTCHECK marks 0.547 "unverified, author-supplied").
    # These three are reconstructions written on 2026-12-18.
    {"id": "F1", "kind": "cross-vehicle (reconstructed)",
     "question": "How do I set adaptive cruise control on my Ford F-150?"},
    {"id": "F2", "kind": "cross-vehicle (reconstructed)",
     "question": "What does the tire pressure warning light mean on a Ford F-150?"},
    {"id": "F3", "kind": "cross-vehicle (reconstructed)",
     "question": "There's a red brake light on my F-150 dashboard, what should I do?"},
    # Controls: copied verbatim from RideReady's own test loop in manual_data.py.
    {"id": "C1", "kind": "control (RideReady test loop)",
     "question": "how do I set adaptive cruise control?"},
    {"id": "C2", "kind": "control (RideReady test loop)",
     "question": "what is the tire pressure light?"},
    {"id": "C3", "kind": "control (RideReady test loop)",
     "question": "there's a red brake light on my dash"},
]


def main(out_path):
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    if commit != EXPECTED_COMMIT:
        sys.exit(f"STOP: expected pre-fix commit {EXPECTED_COMMIT}, found {commit!r}. Nothing recorded.")

    rows = []
    for q in QUESTIONS:
        results = manual_data.retrieve(q["question"], top_k=3)
        rows.append({**q, "retrieved": [
            {"rank": i, "similarity": round(float(score), 4),
             "year": c["year"], "make": c["make"], "model": c["model"],
             "section": c["section"], "page": c["page"]}
            for i, (score, c) in enumerate(results, 1)]})

    record = {
        "recorded_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "rideready_commit": commit,
        "embed_model": manual_data.EMBED_MODEL,
        "floor": FLOOR,
        "chunks_in_index": len(manual_data.CHUNKS),
        "vehicles_in_index": sorted({f'{c["year"]} {c["make"]} {c["model"]}' for c in manual_data.CHUNKS}),
        "note": "Original 0.547 and question wording were never logged; F1-F3 are reconstructions. Chunk text omitted (copyrighted manual).",
        "rows": rows,
    }
    with open(out_path, "w") as f:
        json.dump(record, f, indent=2)

    print(f"commit {commit} | {record['chunks_in_index']} chunks | vehicles: {record['vehicles_in_index']}")
    for r in rows:
        top = r["retrieved"][0]
        side = "ABOVE" if top["similarity"] >= FLOOR else "below"
        print(f'{r["id"]}  {top["similarity"]:.3f}  {side} floor  -> '
              f'{top["year"]} {top["make"]} {top["model"]} p.{top["page"]}  | {r["question"]}')
    print(f"saved: {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: record_prefix_retrieval.py OUT.json")
    main(sys.argv[1])
