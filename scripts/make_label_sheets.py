"""Build blind labeling sheets for the 40 held-out claims.

No Veracite verdict appears anywhere (the judge has not run on held-out
claims when this is generated). Second-reader subset: 10 held-out claims,
random with a fixed seed. Refuses to overwrite label files that exist.

    .venv/bin/python scripts/make_label_sheets.py
"""
import csv
import json
import random
import sys
from pathlib import Path

from veracite.citations import norm_page, resolve
from veracite.claims import claims_for_trace
from veracite.vehicle import chunk_vehicle
from veracite.verdict import _passage

OUT = Path("data/eval/labeling")
READER2_SEED, READER2_N = 7377, 10
LABELS = ["supported", "partial", "not_supported", "found_elsewhere", "wrong_vehicle"]

split = json.loads(Path("data/eval/split.json").read_text())
traces = {json.loads(l)["id"]: json.loads(l) for l in Path(split["source"]).read_text().splitlines() if l.strip()}
heldout = split["heldout"]
reader2 = sorted(random.Random(READER2_SEED).sample(heldout, READER2_N))

for name in ("labels_tanmay.csv", "labels_reader2.csv"):
    if (OUT / name).exists():
        sys.exit(f"STOP: {OUT / name} exists; it may hold labels. Not overwriting.")


def vlabel(chunks):
    v = chunk_vehicle(chunks[0]) if chunks else None
    return f"{chunks[0]['year']} {chunks[0]['make']} {chunks[0]['model']}" if v else "unknown"


def entry(n, cid):
    t = traces[cid.split("-")[0]]
    claim = next(c for c in claims_for_trace(t)[0] if c.id == cid)
    _, checks = resolve(t["answer"], t["retrieved"])
    cited = {c.page for c in checks}
    cited_chunks = [ch for c in checks for ch in c.chunks]
    others = {}
    for ch in t["retrieved"]:
        p = norm_page(ch["page"])
        if p not in cited:
            others.setdefault(p, []).append(ch)
    lines = [f"### {n}. {cid}", "",
             f"**Question:** {t['question']}  ",
             f"**Session vehicle:** {t['vehicle']}", "",
             f"**CLAIM:** {claim.text}", "",
             f"**CITED:** p.{', '.join(sorted(cited))}, page is about: {vlabel(cited_chunks)}", "",
             "> " + _passage(cited_chunks).replace("\n", "\n> "), ""]
    if others:
        lines.append("**Other pages RideReady retrieved:**")
        for p, chs in sorted(others.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
            lines += ["", f"*p.{p}, about: {vlabel(chs)}*", "", "> " + _passage(chs).replace("\n", "\n> ")]
        lines.append("")
    lines += ["**Your label:** write it in the labels CSV.", "", "---", ""]
    return "\n".join(lines)


def sheet(ids, who):
    head = [f"# Labeling sheet ({who}): {len(ids)} claims", "",
            "Read LABELING_GUIDE.md first. Label each claim in the CSV file next to this sheet.", ""]
    return "\n".join(head + [entry(i, cid) for i, cid in enumerate(ids, 1)])


def blank_csv(path, ids):
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["claim_id", "label", "note"])
        for cid in ids:
            w.writerow([cid, "", ""])


GUIDE = """# Labeling guide (Veracite held-out set)

**The one rule:** does the CITED page say what the claim says?
Not "is this good advice?" A claim can be true and still not be on the page it cites.

Write exactly one of these labels per claim:

| Label | Use it when |
|---|---|
| `supported` | The cited page says it, with the same numbers, units and conditions. |
| `partial` | The cited page says it only under a condition the claim drops or changes (a tire size, engine, trim, model year, region or speed). |
| `not_supported` | The cited page does not say it, contradicts it, or the claim adds a fact or instruction that is not on the page, and no other retrieved page says it either. |
| `found_elsewhere` | The cited page does not say it, but one of the OTHER retrieved pages on the sheet does. Put that page in the note, like `p.115`. |
| `wrong_vehicle` | The cited page is about a different vehicle than the claim is about (a different make, model or year). |

Made-up examples (not from the real set):
- Claim "Front tires take 32 psi." Page says "Front: 32 psi". -> `supported`
- Claim "Front tires take 32 psi." Page says "Front: 32 psi (17-inch wheels); 35 psi (19-inch wheels)". -> `partial`
- Claim "Front tires take 32 psi. Check them monthly." Page has the 32 psi but nothing about monthly checks. -> `not_supported` (it adds a fact)
- Claim "Speed must be 20 to 80 mph." Cited page has no speeds; another retrieved page says "20 to 80 mph". -> `found_elsewhere`, note `p.<that page>`
- Question about a Model Y; the page is from the Model 3 manual. -> `wrong_vehicle`

Rules of thumb:
- Judge only from the text on the sheet. Do not use what you know about cars.
- Wording can differ; meaning, numbers, units and conditions must match.
- If you are unsure, pick the closest label and write why in the note.
- Label on your own. Do not look at Veracite's output or ask anyone else.
"""

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "LABELING_GUIDE.md").write_text(GUIDE)
(OUT / "SHEET_tanmay.md").write_text(sheet(heldout, "Tanmay, all held-out"))
(OUT / "SHEET_reader2.md").write_text(sheet(reader2, "second reader"))
blank_csv(OUT / "labels_tanmay.csv", heldout)
blank_csv(OUT / "labels_reader2.csv", reader2)
(OUT / "reader2_subset.json").write_text(json.dumps({"seed": READER2_SEED, "n": READER2_N, "claim_ids": reader2}, indent=2) + "\n")
print(f"held-out {len(heldout)} | second-reader subset {len(reader2)}: {', '.join(reader2)}")
print("wrote:", ", ".join(sorted(p.name for p in OUT.iterdir())))
