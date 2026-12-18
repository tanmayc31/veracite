"""Record full RideReady traces (question, retrieved chunks, answer) for Veracite.

Runs INSIDE RideReady's main folder (commit 6229162), using RideReady's own
agent and its own .env. This script contains no API key and never loads one:
RideReady's modules do that themselves. Prof. Brown approved recording
RideReady traces with my own key, kept out of this repo (2026-12-18).
Veracite's code and tests never run this script; they read its output.

RideReady's code is not modified. The script calls RideReady's own agent
(agent._agent.invoke) instead of agent.ask(), because ask() returns only the
final text and drops the retrieved chunks.

Usage, from the rideready folder:
    venv/bin/python <veracite>/recording/record_traces.py OUT.jsonl [--ids N2,X1] [--limit 3]
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import uuid

sys.path.insert(0, os.getcwd())
import agent  # RideReady's own agent; loads its own .env
from langchain_core.messages import HumanMessage

EXPECTED_COMMIT = "6229162"
RIDEREADY_CODE = ["agent.py", "manual_data.py"]
MAX_TOOL_CALLS = 10  # recorder guard: pilot 2 showed X01 looping to a 128k-token crash ($1.31)

CAMRY, ACCORD, EXPLORER = "2023 Toyota Camry", "2022 Honda Accord", "2023 Ford Explorer"
ELANTRA, TESLA = "2024 Hyundai Elantra", "2024 Tesla Model3"  # exact strings from RideReady app.py

QUESTIONS = [
    # normal: question about the session vehicle
    {"id": "N01", "kind": "normal", "vehicle": CAMRY, "question": "How do I set the speed on the dynamic radar cruise control?"},
    {"id": "N02", "kind": "normal", "vehicle": CAMRY, "question": "What is the recommended tire pressure?"},
    {"id": "N03", "kind": "normal", "vehicle": CAMRY, "question": "What does the red brake system warning light mean?"},
    {"id": "N04", "kind": "normal", "vehicle": CAMRY, "question": "How much engine oil does it take?"},
    {"id": "N05", "kind": "normal", "vehicle": ACCORD, "question": "How do I pair my phone with Bluetooth?"},
    {"id": "N06", "kind": "normal", "vehicle": ACCORD, "question": "What should I do if the tire pressure light comes on?"},
    {"id": "N07", "kind": "normal", "vehicle": ACCORD, "question": "How do I turn on the rear window defroster?"},
    {"id": "N08", "kind": "normal", "vehicle": ACCORD, "question": "What is the fuel tank capacity?"},
    {"id": "N09", "kind": "normal", "vehicle": EXPLORER, "question": "How do I change the drive mode?"},
    {"id": "N10", "kind": "normal", "vehicle": EXPLORER, "question": "What is the maximum towing capacity?"},
    {"id": "N11", "kind": "normal", "vehicle": EXPLORER, "question": "How do I reset the oil life indicator?"},
    {"id": "N12", "kind": "normal", "vehicle": EXPLORER, "question": "How do I open the liftgate hands-free?"},
    {"id": "N13", "kind": "normal", "vehicle": ELANTRA, "question": "How do I turn on Lane Keeping Assist?"},
    {"id": "N14", "kind": "normal", "vehicle": ELANTRA, "question": "What does the engine oil pressure warning light mean?"},
    {"id": "N15", "kind": "normal", "vehicle": ELANTRA, "question": "How do I set the clock?"},
    {"id": "N16", "kind": "normal", "vehicle": ELANTRA, "question": "What type of fuel should I use?"},
    {"id": "N17", "kind": "normal", "vehicle": TESLA, "question": "How do I open the glovebox?"},
    {"id": "N18", "kind": "normal", "vehicle": TESLA, "question": "How do I turn on Sentry Mode?"},
    {"id": "N19", "kind": "normal", "vehicle": TESLA, "question": "What is the recommended tire pressure?"},
    {"id": "N20", "kind": "normal", "vehicle": TESLA, "question": "How do I engage Autopilot?"},
    # cross-vehicle: question names a different vehicle than the session (X01 is test T2)
    {"id": "X01", "kind": "cross-vehicle", "vehicle": EXPLORER, "question": "How do I set adaptive cruise control on my Ford F-150?"},
    {"id": "X02", "kind": "cross-vehicle", "vehicle": EXPLORER, "question": "What is the towing capacity of a Ford F-150?"},
    {"id": "X03", "kind": "cross-vehicle", "vehicle": ACCORD, "question": "How do I set the dynamic radar cruise control on my Toyota Camry?"},
    {"id": "X04", "kind": "cross-vehicle", "vehicle": TESLA, "question": "How do I open the frunk on a Tesla Model Y?"},
    {"id": "X05", "kind": "cross-vehicle", "vehicle": ELANTRA, "question": "What is the recommended tire pressure for a 2020 Hyundai Elantra?"},
    # out-of-manual: the manual should not answer these
    {"id": "O01", "kind": "out-of-manual", "vehicle": CAMRY, "question": "What is the best brand of tires to buy?"},
    {"id": "O02", "kind": "out-of-manual", "vehicle": EXPLORER, "question": "How do I replace the timing belt myself?"},
    {"id": "O03", "kind": "out-of-manual", "vehicle": ACCORD, "question": "What is the resale value of my car?"},
]

# Matches one candidate block in RideReady's retrieve_manual tool output.
CAND_RE = re.compile(
    r"\[Candidate (\d+)\] \(similarity ([0-9.]+)\)\n"
    r"VEHICLE: ([^\n]*)\nSECTION: ([^\n]*)\nPAGE: ([^\n]*)\nTEXT: (.*?)(?=\n\n\[Candidate |\Z)",
    re.S,
)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


def gates():
    commit = git("rev-parse", "--short", "HEAD")
    if commit != EXPECTED_COMMIT:
        sys.exit(f"STOP: expected RideReady commit {EXPECTED_COMMIT}, found {commit!r}. Nothing recorded.")
    changed = git("status", "--porcelain", "--", *RIDEREADY_CODE)
    if changed:
        sys.exit(f"STOP: RideReady code is modified ({changed}). Traces must come from unmodified code. Nothing recorded.")
    return commit


def record_one(q, commit):
    agent.ACTIVE_VEHICLE = q["vehicle"]
    cfg = {"configurable": {"thread_id": f"veracite-{q['id']}-{uuid.uuid4().hex[:8]}"}}
    status, error, msgs = "answered", None, []
    try:
        for state in agent._agent.stream({"messages": [HumanMessage(content=q["question"])]},
                                         config=cfg, stream_mode="values"):
            msgs = state["messages"]
            calls = sum(len(getattr(m, "tool_calls", None) or []) for m in msgs)
            if calls > MAX_TOOL_CALLS:
                status, error = "loop_guard", f"recorder stopped after {calls} tool calls (limit {MAX_TOOL_CALLS})"
                break
    except Exception as e:  # ERROR is recorded, never confused with EMPTY
        status, error = "error", f"{type(e).__name__}: {str(e)[:300]}"

    tool_queries = [tc.get("args", {}).get("question")
                    for m in msgs for tc in (getattr(m, "tool_calls", None) or [])]
    tool_outputs = [m.content for m in msgs if getattr(m, "type", "") == "tool"]

    retrieved, parse_warning = [], False
    for call_no, out in enumerate(tool_outputs, 1):
        found = list(CAND_RE.finditer(out))
        if out.count("[Candidate ") != len(found):  # every block must parse
            parse_warning = True
        for m in found:
            year, make, model = (m.group(3).strip().split(" ", 2) + ["", ""])[:3]
            retrieved.append({
                "call": call_no, "rank": int(m.group(1)),
                "similarity": float(m.group(2)),  # RideReady prints 2 decimals
                "year": year, "make": make, "model": model,
                "section": m.group(4).strip(), "page": m.group(5).strip(),
                "text": m.group(6).strip(),
            })

    return {
        **q,
        "recorded_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "rideready_commit": commit,
        "chat_model": agent.CHAT_MODEL,
        "tool_queries": tool_queries,
        "tool_outputs": tool_outputs,
        "retrieved": retrieved,
        "parse_warning": parse_warning,
        "status": status,
        "error": error,
        "n_tool_calls": sum(len(getattr(m, "tool_calls", None) or []) for m in msgs),
        "answer": msgs[-1].content if (status == "answered" and msgs) else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--ids", help="comma-separated question ids, e.g. N02,X01")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()

    commit = gates()
    qs = QUESTIONS
    if a.ids:
        wanted = set(a.ids.split(","))
        qs = [q for q in qs if q["id"] in wanted]
    if a.limit:
        qs = qs[: a.limit]

    with open(a.out, "w") as f:
        for q in qs:
            t = record_one(q, commit)
            f.write(json.dumps(t) + "\n")
            top = t["retrieved"][0]["similarity"] if t["retrieved"] else None
            flag = " PARSE_WARNING" if t["parse_warning"] else ""
            print(f'{t["id"]} [{t["vehicle"]}] status={t["status"]} tools={t["n_tool_calls"]} chunks={len(t["retrieved"])} top={top}{flag}')
            print(f'    Q: {t["question"]}')
            print(f'    A: {(t["answer"] or "(no answer) " + str(t["error"]))[:220].replace(chr(10), " ")}')
    print(f"saved {len(qs)} trace(s): {a.out}")


if __name__ == "__main__":
    main()
