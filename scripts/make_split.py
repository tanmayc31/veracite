"""Freeze the held-out / development split of real claims.

Run once, before any judge call on real claims. Reproducible: same input
file + same seed -> same split. Refuses to overwrite an existing split, so
the held-out set cannot be redrawn after seeing results.

    .venv/bin/python scripts/make_split.py
"""
import datetime
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

from veracite.citations import resolve
from veracite.claims import claims_for_trace

SEED = 7375  # the course number
HELDOUT_SIZE = 40
SRC = Path("data/recorded/traces_v1.jsonl")
OUT = Path("data/eval/split.json")

if OUT.exists():
    sys.exit(f"STOP: {OUT} already exists. The held-out split is frozen; delete it only on purpose and log why.")

traces = [json.loads(l) for l in SRC.read_text().splitlines() if l.strip()]
kind = {t["id"]: t["kind"] for t in traces}
claims = []
for t in traces:
    if resolve(t["answer"], t["retrieved"])[0] == "cited":
        claims += [c.id for c in claims_for_trace(t)[0]]

if len(claims) < HELDOUT_SIZE:
    sys.exit(f"STOP: only {len(claims)} claims, need {HELDOUT_SIZE} for the held-out set.")

heldout = sorted(random.Random(SEED).sample(claims, HELDOUT_SIZE))
dev = sorted(set(claims) - set(heldout))
by_kind = lambda ids: dict(Counter(kind[i.split("-")[0]] for i in ids))

split = {
    "created_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    "seed": SEED,
    "source": str(SRC),
    "source_sha256_12": hashlib.sha256(SRC.read_bytes()).hexdigest()[:12],
    "total_claims": len(claims),
    "heldout": heldout,
    "dev": dev,
    "heldout_by_kind": by_kind(heldout),
    "dev_by_kind": by_kind(dev),
    "rule": "Made before any judge call on real claims. Held-out claims are never used to tune the judge prompt.",
}
OUT.write_text(json.dumps(split, indent=2) + "\n")
print(f"total {len(claims)} | held-out {len(heldout)} {split['heldout_by_kind']} | dev {len(dev)} {split['dev_by_kind']}")
print("dev claims:", ", ".join(dev))
print(f"saved {OUT}")
