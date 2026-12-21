"""Self-contained HTML review report from a verdicts file.

Standard library only: no server, no network, no JavaScript libraries.
Every piece of text is HTML-escaped, so manual text can never run as code.
Every number shown is computed from the verdicts file or the accuracy report.
The facts line is a reading aid; it never changes a verdict.
"""
from __future__ import annotations

import html
from collections import Counter

ORDER = ["wrong_vehicle", "fake_citation", "unsupported", "partial", "found_elsewhere",
         "unverified", "unknown_vehicle", "no_citation", "supported"]
TONE = {"supported": "ok", "partial": "warn", "found_elsewhere": "warn", "unsupported": "bad",
        "fake_citation": "bad", "wrong_vehicle": "bad", "unknown_vehicle": "muted",
        "unverified": "muted", "no_citation": "muted"}

CSS = """
:root{--bg:#f6f5f1;--fg:#1c1c1a;--muted:#6d6c66;--card:#fff;--line:#e4e2da;--ok:#2f7d52;--warn:#c2811d;--bad:#c23b2e;--mut:#8a8982;--accent:#1f3a5f;--band:#1f3a5f;--bandfg:#f3f1ea}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#eceae3;--muted:#a3a199;--card:#1d1d1b;--line:#32312d;--accent:#8fb0e0;--band:#22344d;--bandfg:#eceae3}}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--fg)}
.band{background:var(--band);color:var(--bandfg);padding:30px 20px 26px}.band>div{max-width:1180px;margin:0 auto}
.band h1{margin:0;font-size:27px;letter-spacing:-.01em}.band p{margin:6px 0 0;opacity:.8;font-size:13px}
main{max-width:1180px;margin:0 auto;padding:0 20px 70px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:-18px 0 8px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.kpi .big{font-size:38px;font-weight:750;line-height:1.1;letter-spacing:-.02em}.kpi .big span{font-size:20px;color:var(--muted);font-weight:600}
.kpi .lbl{font-size:13px;font-weight:600;margin-top:4px}.kpi .sub{font-size:12.5px;color:var(--muted);margin-top:4px}
.kpi.good{border-top:4px solid var(--ok)}.kpi.warnk{border-top:4px solid var(--warn)}.kpi.badk{border-top:4px solid var(--bad)}.kpi.neutral{border-top:4px solid var(--accent)}
h2{font-size:18px;margin:36px 0 12px}
.stack{display:flex;height:16px;border-radius:8px;overflow:hidden;border:1px solid var(--line)}.stack i{display:block}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--muted);margin-top:8px}.legend b{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.ok{background:var(--ok)}.warn{background:var(--warn)}.bad{background:var(--bad)}.muted{background:var(--mut)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}.panel h3{margin:0 0 10px;font-size:13px;color:var(--muted);font-weight:650;text-transform:uppercase;letter-spacing:.04em}
.bar{display:grid;grid-template-columns:160px 1fr 36px;align-items:center;gap:8px;font-size:13px;margin:6px 0}.bar i{display:block;height:9px;border-radius:5px;background:var(--accent)}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:600;font-size:13px}
.tools{position:sticky;top:0;z-index:2;background:var(--bg);display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:10px 0 12px}
.tools button{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:16px;padding:5px 12px;font-size:13px;cursor:pointer}
.tools button.on{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.tools input{flex:1;min-width:200px;padding:7px 11px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:0;margin:0 0 12px}
.card>summary{list-style:none;cursor:pointer;display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:12px 16px;font-size:13px;color:var(--muted)}
.card>summary::-webkit-details-marker{display:none}.card>summary .claimline{color:var(--fg);font-size:14px;flex:1 1 320px}
.card .body{padding:0 16px 14px}
.badge{font-weight:700;font-size:11.5px;padding:2px 9px;border-radius:10px;color:#fff;letter-spacing:.02em}
.q{margin:2px 0 10px;font-size:14px;color:var(--muted)}.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media (max-width:760px){.cols{grid-template-columns:1fr}}
.cols h4{margin:4px 0 6px;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}.claim{font-size:15px;font-weight:600;margin:0}
.passage{font-size:13px;white-space:pre-wrap;max-height:240px;overflow:auto;border-left:3px solid var(--line);padding-left:10px}
dl{display:grid;grid-template-columns:150px 1fr;gap:4px 12px;font-size:13px;margin:12px 0 0;padding-top:10px;border-top:1px dashed var(--line)}dt{color:var(--muted)}dd{margin:0}
.miss{color:var(--bad);font-weight:650}.meta{color:var(--muted);font-size:13px}
"""

JS = """
const cards=[...document.querySelectorAll('.card')];let filt='all';
function apply(){const q=document.getElementById('q').value.toLowerCase();let n=0;
cards.forEach(c=>{const ok=(filt==='all'||c.dataset.v===filt)&&c.dataset.t.includes(q);c.style.display=ok?'':'none';if(ok)n++});
document.getElementById('n').textContent=n+' shown';}
document.querySelectorAll('.tools button').forEach(b=>b.onclick=()=>{filt=b.dataset.f;
document.querySelectorAll('.tools button').forEach(x=>x.classList.toggle('on',x===b));apply()});
document.getElementById('q').oninput=apply;apply();
"""


def e(x) -> str:
    return html.escape("" if x is None else str(x))


def _kpi(tone: str, big: str, label: str, sub: str = "") -> str:
    return f'<div class="kpi {tone}"><div class="big">{big}</div><div class="lbl">{e(label)}</div><div class="sub">{e(sub)}</div></div>'


def _hero(rows: list[dict], verdicts: Counter, acc: dict | None) -> str:
    flagged = len(rows) - verdicts.get("supported", 0)
    claims = _kpi("neutral", str(len(rows)), "claims checked",
                  f"{verdicts.get('supported', 0)} supported, {flagged} flagged or unverifiable")
    if not acc:
        return f'<div class="kpis">{claims}{_kpi("badk", str(flagged), "claims flagged")}</div>'
    fc, fa = acc["failures_caught"], acc["false_alarms"]
    missed = fc["of"] - fc["veracite"]
    return ('<div class="kpis">'
            + _kpi("good", f'{fc["veracite"]}<span>/{fc["of"]}</span>', "human-labeled failures caught",
                   f'similarity rule (RideReady): {fc["baseline"]}/{fc["of"]}')
            + _kpi("warnk", f'{fa["veracite"]}<span>/{fa["of"]}</span>', "false alarms on correct claims",
                   "flagged, but a human said supported")
            + _kpi("badk", f'{missed}<span>/{fc["of"]}</span>', "failures passed as supported",
                   ", ".join(acc.get("false_supported_any_type", [])))
            + claims + "</div>"
            + f'<p class="meta">Held-out evaluation: {acc["n_scored"]} claims labeled blind by {e(acc["labeler"])}. Judge: {e(acc["judge"])}.</p>')


def _stack(verdicts: Counter) -> str:
    total = sum(verdicts.values()) or 1
    segs = "".join(f'<i class="{TONE.get(v, "muted")}" style="flex:{verdicts[v]}" title="{e(v)}: {verdicts[v]}"></i>'
                   for v in reversed(ORDER) if verdicts.get(v))
    legend = "".join(f'<span><b class="{TONE.get(v, "muted")}"></b>{e(v)} {verdicts[v]} ({100 * verdicts[v] / total:.0f}%)</span>'
                     for v in reversed(ORDER) if verdicts.get(v))
    return f'<div class="stack">{segs}</div><div class="legend">{legend}</div>'


def _bars(title: str, counts: Counter) -> str:
    top = max(counts.values()) if counts else 1
    rows = "".join(f'<div class="bar"><span>{e(k)}</span><i style="width:{100 * v / top:.0f}%"></i><b>{v}</b></div>'
                   for k, v in counts.most_common())
    return f'<div class="panel"><h3>{e(title)}</h3>{rows or "<p class=meta>none</p>"}</div>'


def _accuracy(acc: dict) -> str:
    fc, fa, pl = acc["failures_caught"], acc["false_alarms"], acc["pass_line"]
    table = ('<table><tr><th></th><th>Veracite</th><th>Baseline: similarity &ge; 0.25</th></tr>'
             f'<tr><td>Agreement with human labels</td><td>{acc["agreement"]} of {acc["n_scored"]}</td><td>&nbsp;</td></tr>'
             f'<tr><td>Human-labeled failures caught</td><td>{fc["veracite"]} of {fc["of"]}</td><td>{fc["baseline"]} of {fc["of"]}</td></tr>'
             f'<tr><td>False alarms on human-supported claims</td><td>{fa["veracite"]} of {fa["of"]}</td><td>{fa["baseline"]} of {fa["of"]}</td></tr>'
             f'<tr><td>Pass line (0 false supported on wrong vehicle; at most 2 false mismatch)</td>'
             f'<td>{"met" if pl["passed"] else "not met"} ({pl["false_supported_on_wrong_vehicle"]} / {pl["false_mismatch"]})</td><td>&nbsp;</td></tr></table>'
             f'<p class="meta">Excluded as not a claim (splitter fragments): {acc["n_excluded_not_a_claim"]}.</p>')
    by = "".join(f'<tr><td>{e(k)}</td><td>{d["n"]}</td><td>{d["veracite_agrees"]}</td><td>{d["baseline_flags_as_failure"]}</td></tr>'
                 for k, d in acc["by_human_label"].items())
    dis = "".join(f'<tr><td>{e(r["claim_id"])}</td><td>{e(r["human"])}{" p." + e(r["human_page"]) if r.get("human_page") else ""}</td>'
                  f'<td>{e(r["veracite_verdict"])}{" p." + e(r["veracite_page"]) if r.get("veracite_page") else ""}</td><td>{e(r["human_note"])}</td></tr>'
                  for r in acc["rows"] if r["human"] != "not_a_claim" and not r.get("agree"))
    return (f'<div class="panel">{table}</div><div class="grid" style="margin-top:14px">'
            f'<div class="panel"><h3>By human label</h3><table><tr><th>Label</th><th>n</th><th>Veracite agrees</th><th>Baseline flags</th></tr>{by}</table></div>'
            f'<div class="panel"><h3>Every disagreement</h3><table><tr><th>Claim</th><th>Human</th><th>Veracite</th><th>Human note</th></tr>{dis}</table></div></div>')


def _card(r: dict, facts, missing_facts) -> str:
    v = r["verdict"]
    miss = missing_facts(r["claim"], r["passage"])
    dl = [("vehicle check", f'{r["subject_check"]}: {r.get("subject_reason") or ""}'),
          ("judge", f'{r["support"]}' + (f' ({r["judge_source"]})' if r.get("judge_source") else "") +
           (f': {r["support_reason"]}' if r.get("support_reason") else ""))]
    if r.get("judge_quote"):
        dl.append(("judge quote", f'"{r["judge_quote"]}" ({"found" if r.get("quote_found") else "NOT found"} in passage)'))
    if r.get("found_elsewhere_page"):
        dl.append((f'supported on p.{r["found_elsewhere_page"]}', r.get("elsewhere_quote") or ""))
    for n in r.get("notes") or []:
        dl.append(("note", n))
    dl.append(("facts in claim", ", ".join(facts(r["claim"])) or "none"))
    dl.append(("facts in passage", ", ".join(facts(r["passage"])) or "none"))
    dd = "".join(f"<dt>{e(k)}</dt><dd>{e(val)}</dd>" for k, val in dl)
    if miss:
        dd += f'<dt>not found verbatim</dt><dd class="miss">{e(", ".join(miss))}</dd>'
    text = " ".join([r["claim_id"], v, r["claim"], r["question"], r["passage"], r["session_vehicle"]]).lower()
    opened = "" if v == "supported" else " open"
    return (f'<details class="card" data-v="{e(v)}" data-t="{e(text)}"{opened}><summary>'
            f'<span class="badge {TONE.get(v, "muted")}">{e(v)}</span><b>{e(r["claim_id"])}</b>'
            f'<span class="claimline">{e(r["claim"])}</span><span>p.{e(",".join(r["cited_pages"]) or "-")}</span></summary>'
            f'<div class="body"><div class="q">Q: {e(r["question"])} &middot; session: {e(r["session_vehicle"])}'
            f'{" &middot; " + e(r["failure_type"]) if r.get("failure_type") else ""}</div><div class="cols">'
            f'<div><h4>Claim (about: {e(r["subject"])})</h4><p class="claim">{e(r["claim"])}</p></div>'
            f'<div><h4>Cited passage ({e(r["passage_vehicle"])}, {e(r["citation"])})</h4>'
            f'<div class="passage">{e(r["passage"] or "(no passage: cited page not in the trace)")}</div></div>'
            f'</div><dl>{dd}</dl></div></details>')


def build_html(rows: list[dict], accuracy: dict | None = None, title: str = "Veracite review report", meta: str = "") -> str:
    from .cli import facts, missing_facts  # shared with `veracite show`
    verdicts = Counter(r["verdict"] for r in rows)
    ftypes = Counter(r["failure_type"] for r in rows if r.get("failure_type"))
    cars = Counter(r["session_vehicle"] or "(none)" for r in rows)
    order = {v: i for i, v in enumerate(ORDER)}
    cards = "".join(_card(r, facts, missing_facts) for r in sorted(rows, key=lambda r: (order.get(r["verdict"], 99), r["claim_id"])))
    buttons = f'<button class="on" data-f="all">all {len(rows)}</button>' + "".join(
        f'<button data-f="{e(v)}">{e(v)} {verdicts[v]}</button>' for v in ORDER if verdicts.get(v))
    acc = f"<h2>Accuracy on held-out claims</h2>{_accuracy(accuracy)}" if accuracy else ""
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{e(title)}</title><style>{CSS}</style></head><body>"
            f"<div class=\"band\"><div><h1>{e(title)}</h1><p>{e(meta)}</p></div></div><main>"
            f"{_hero(rows, verdicts, accuracy)}"
            f"<h2>Verdicts across all {len(rows)} claims</h2>{_stack(verdicts)}"
            f"<div class=\"grid\" style=\"margin-top:16px\">{_bars('Failure types', ftypes)}{_bars('Session vehicle', cars)}</div>"
            f"{acc}<h2>Review queue</h2><p class=\"meta\">Failures first and open; supported claims are collapsed (click to expand). "
            "The facts line is a reading aid and never changes a verdict.</p>"
            f"<div class=\"tools\">{buttons}<input id=\"q\" placeholder=\"search claims, questions, passages\"><span id=\"n\" class=\"meta\"></span></div>"
            f"{cards}<script>{JS}</script></main></body></html>")
