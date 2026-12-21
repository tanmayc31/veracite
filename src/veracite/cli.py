"""Command line: `veracite check` runs the pipeline, `veracite show` displays results.

check  gates -> claims -> verdicts; writes output/verdicts.jsonl, an audit in
       reports/, and one RUN_LOG.md entry per run (also when a gate stops it).
show   claim and cited passage side by side, with the facts (numbers + units,
       years, tire sizes, engine sizes) pulled out of both, so year, trim,
       units and scope stay visible. The facts line is a reading aid only;
       it never changes a verdict.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
import textwrap
from collections import Counter
from itertools import zip_longest
from pathlib import Path

from . import __version__
from .citations import resolve
from .claims import claims_for_trace
from .judge import PROMPT_VERSION, ClaudeCLIJudge, RecordedJudge, RecordingJudge
from .verdict import check_claim

VERDICTS = {"supported", "partial", "unsupported", "wrong_vehicle", "unknown_vehicle",
            "fake_citation", "found_elsewhere", "unverified", "no_citation"}
REQUIRED = ("id", "question", "vehicle", "answer", "retrieved")
RUN_LOG_HEADER = "# RUN_LOG — Veracite\n\nOne entry per run, written by `veracite check`. Newest last.\n"

_UNIT = (r"psi|kpa|kgf/cm\s?2|bar|mph|km/h|quarts?|qt|liters?|l\b|gallons?|gal|lbs?|kg|"
         r"ft\s?•?\s?lbf|n\s?•?\s?m|°\s?[fc]|miles|km|feet|ft|inches|minutes|seconds|%")
_FACT = re.compile(
    rf"\b\d+(?:\.\d+)?\s*(?:{_UNIT})"            # number + unit
    r"|\b(?:19[89]\d|20[0-4]\d)\b"               # model year
    r"|\b[PT]?\d{3}/\d{2}[A-Z]?\d{2}\b"          # tire size, e.g. 235/40R19, T155/70D17
    r"|\b\d\.\d\s?L\b|\bV[68]\b|\b\d-cylinder\b",  # engine
    re.I)


def facts(text: str) -> list[str]:
    seen, out = set(), []
    for m in _FACT.finditer(text or ""):
        f = " ".join(m.group(0).split())
        if f.lower() not in seen:
            seen.add(f.lower())
            out.append(f)
    return out


def _squash(s: str) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def missing_facts(claim: str, passage: str) -> list[str]:
    p = _squash(passage)
    return [f for f in facts(claim) if _squash(f) not in p]


def _now():
    return datetime.datetime.now().astimezone()


def _git(*args) -> str:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def load_traces(path) -> tuple[list[dict], list[str]]:
    p = Path(path)
    if not p.exists():
        return [], [f"input not found: {path}"]
    traces, problems = [], []
    for n, line in enumerate(p.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            t = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append(f"line {n}: not JSON ({e.msg})")
            continue
        missing = [k for k in REQUIRED if k not in t]
        if missing:
            problems.append(f"line {n} ({t.get('id', '?')}): missing {missing}")
        traces.append(t)
    if not traces and not problems:
        problems.append("input has no traces")
    return traces, problems


def _gate(name, passed, detail):
    return {"gate": name, "passed": bool(passed), "detail": detail}


def _judge(a):
    if a.judge == "live":
        return RecordingJudge(ClaudeCLIJudge(cmd=(a.claude_cmd, "-p"), timeout=a.timeout), a.cache)
    return RecordedJudge(a.cache)


def _count_lines(path) -> int:
    p = Path(path)
    return sum(1 for l in p.read_text().splitlines() if l.strip()) if p.exists() else 0


def cmd_check(a, argv) -> int:
    started = _now()
    run_id = started.strftime("%Y%m%d-%H%M%S-") + f"{started.microsecond // 1000:03d}"  # ms: runs in the same second must not overwrite each other
    traces, problems = load_traces(a.traces)
    gates = [_gate("G1 input contract", not problems,
                   "; ".join(problems) if problems else f"{len(traces)} traces, all required fields present")]
    if a.judge == "live":
        found = shutil.which(a.claude_cmd) is not None
        gates.append(_gate("G2 judge available", found, f"`{a.claude_cmd}` {'found' if found else 'not found on PATH'}"))
    cache_before = _count_lines(a.cache)
    wanted = None
    if a.split:
        sp = Path(a.split_file)
        if sp.exists():
            wanted = set(json.loads(sp.read_text())[a.split])
            gates[0]["detail"] += f"; split {a.split}: {len(wanted)} claim ids"
        else:
            gates[0] = _gate("G1 input contract", False, f"split file not found: {sp}")

    rows, skipped_total, no_cite, cited = [], 0, 0, 0
    if all(g["passed"] for g in gates):
        judge = _judge(a)
        for t in traces:
            if resolve(t.get("answer"), t.get("retrieved") or [])[0] == "no_citation":
                no_cite += 1
                continue
            cited += 1
            claims, skipped = claims_for_trace(t)
            skipped_total += len(skipped)
            for c in claims:
                if wanted is not None and c.id not in wanted:
                    continue
                v = check_claim(c, t, judge, subject_check=not a.no_subject_check)
                rows.append(v.to_dict())
                if a.judge == "live":
                    print(f"  {len(rows):>3} {v.claim_id:<8} {v.verdict}", flush=True)
        bad = sorted({r["verdict"] for r in rows} - VERDICTS)
        gates.append(_gate("G3 output contract", not bad,
                           f"{len(rows)} claims, every verdict in the allowed set" if not bad
                           else f"verdicts outside the contract: {bad}"))
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(r) + "\n" for r in rows))

    passed = all(g["passed"] for g in gates)
    status = "OK" if passed else ("STOPPED at " + next(g["gate"] for g in gates if not g["passed"]))
    audit = {
        "run_id": run_id, "status": status, "split": a.split,
        "subject_check": "off" if a.no_subject_check else "on",
        "started_at": started.isoformat(timespec="seconds"),
        "finished_at": _now().isoformat(timespec="seconds"),
        "veracite_version": __version__,
        "command": "veracite " + " ".join(argv),
        "git_commit": _git("rev-parse", "--short", "HEAD"),
        "git_uncommitted_changes": bool(_git("status", "--porcelain")),
        "input": {"path": str(a.traces), "traces": len(traces),
                  "sha256_12": hashlib.sha256(Path(a.traces).read_bytes()).hexdigest()[:12]
                  if Path(a.traces).exists() else None},
        "judge": {"mode": a.judge, "prompt_version": PROMPT_VERSION, "cache": str(a.cache),
                  "cache_records_before": cache_before, "cache_records_after": _count_lines(a.cache)},
        "gates": gates,
        "cited_answers": cited, "answers_without_citation": no_cite,
        "claims": len(rows), "filler_sentences_skipped": skipped_total,
        "verdicts": dict(Counter(r["verdict"] for r in rows)),
        "failure_types": dict(Counter(r["failure_type"] for r in rows if r["failure_type"])),
        "judge_answer_sources": dict(Counter(r["judge_source"] or "not judged" for r in rows)),
        "verdicts_file": str(a.out) if rows else None,
    }
    reports = Path(a.reports)
    reports.mkdir(parents=True, exist_ok=True)
    audit_path = reports / f"audit-{run_id}.json"
    audit_path.write_text(json.dumps(audit, indent=2) + "\n")
    _append_run_log(Path(a.run_log), audit, audit_path)

    print(f"veracite check: {status}")
    for g in gates:
        print(f"  {'PASS' if g['passed'] else 'FAIL'}  {g['gate']}: {g['detail']}")
    if rows:
        print(f"  claims: {len(rows)} from {cited} cited answers; {no_cite} answers with no citation; "
              f"{skipped_total} filler sentences skipped")
        print("  verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(audit["verdicts"].items())))
    print(f"  audit: {audit_path}")
    return 0 if passed else (2 if not gates[0]["passed"] or len(gates) > 1 and not gates[1]["passed"] else 3)


def _append_run_log(path: Path, audit: dict, audit_path: Path):
    if not path.exists():
        path.write_text(RUN_LOG_HEADER)
    j = audit["judge"]
    lines = [
        f"\n## {audit['run_id']} — veracite check ({audit['status']})",
        f"- Command: `{audit['command']}`",
        f"- Commit: {audit['git_commit'] or 'unknown'} (uncommitted changes: {'yes' if audit['git_uncommitted_changes'] else 'no'})",
        f"- Input: {audit['input']['path']} (sha256 {audit['input']['sha256_12']}, {audit['input']['traces']} traces)",
        f"- Split: {audit['split'] or 'all claims'}",
        f"- Judge: {j['mode']}, prompt {j['prompt_version']}, cache {j['cache']} "
        f"({j['cache_records_before']} -> {j['cache_records_after']} records)",
        "- Gates: " + "; ".join(f"{g['gate']} {'PASS' if g['passed'] else 'FAIL'} ({g['detail']})" for g in audit["gates"]),
    ]
    if audit["claims"]:
        lines += [
            f"- Claims: {audit['claims']} from {audit['cited_answers']} cited answers; "
            f"{audit['answers_without_citation']} answers with no citation; "
            f"{audit['filler_sentences_skipped']} filler sentences skipped",
            "- Verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(audit["verdicts"].items())),
            "- Failure types: " + (", ".join(f"{k} {v}" for k, v in sorted(audit["failure_types"].items())) or "none"),
            "- Judge answers: " + ", ".join(f"{k} {v}" for k, v in sorted(audit["judge_answer_sources"].items())),
        ]
    lines.append(f"- Audit: {audit_path}")
    with path.open("a") as f:
        f.write("\n".join(lines) + "\n")


def render(r: dict, width: int = 120) -> str:
    col = max(30, (width - 3) // 2)
    head = [
        "=" * width,
        f"{r['claim_id']}  verdict: {r['verdict']}" + (f"  ({r['failure_type']})" if r.get("failure_type") else ""),
        f"question: {r['question']}",
        f"session vehicle: {r['session_vehicle']} | claim is about: {r['subject']} ({r['subject_source']})",
        f"citation: {r['citation']} p.{','.join(r['cited_pages']) or '-'} | vehicle check: {r['subject_check']}"
        + (f" ({r['subject_reason']})" if r.get("subject_reason") else ""),
        f"judge: {r['support']}" + (f" ({r['judge_source']})" if r.get("judge_source") else "")
        + (f": {r['support_reason']}" if r.get("support_reason") else ""),
    ]
    if r.get("judge_quote"):
        head.append(f"judge quote: \"{r['judge_quote']}\" ({'found' if r['quote_found'] else 'NOT found'} in passage)")
    if r.get("found_elsewhere_page"):
        head.append(f"supported instead on p.{r['found_elsewhere_page']}"
                    + (f": \"{r['elsewhere_quote']}\"" if r.get('elsewhere_quote') else ""))
    for n in r.get("notes") or []:
        head.append(f"note: {n}")
    left = textwrap.wrap(r["claim"], col) or [""]
    right = textwrap.wrap(r["passage"] or "(no passage: cited page not in the trace)", col)
    body = [f"{'CLAIM':<{col}} | CITED PASSAGE ({r['passage_vehicle']}, p.{','.join(r['cited_pages'])})",
            f"{'-' * col}-+-{'-' * col}"]
    body += [f"{l:<{col}} | {rt}" for l, rt in zip_longest(left, right, fillvalue="")]
    miss = missing_facts(r["claim"], r["passage"])
    tail = [
        f"facts in claim:   {', '.join(facts(r['claim'])) or 'none'}",
        f"facts in passage: {', '.join(facts(r['passage'])) or 'none'}",
        f"claim facts not found verbatim in passage: {', '.join(miss) or 'none'}",
    ]
    return "\n".join(head + body + tail)


def cmd_show(a) -> int:
    p = Path(a.verdicts)
    if not p.exists():
        print(f"no verdicts file at {p}; run `veracite check` first", file=sys.stderr)
        return 2
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    if a.id:
        rows = [r for r in rows if r["claim_id"] == a.id or r["trace_id"] == a.id]
    if a.verdict:
        rows = [r for r in rows if r["verdict"] == a.verdict]
    if a.limit:
        rows = rows[: a.limit]
    width = a.width or shutil.get_terminal_size((120, 40)).columns
    for r in rows:
        print(render(r, width))
    print(f"\n{len(rows)} claim(s) shown")
    return 0


def cmd_report(a) -> int:
    from .report import build_html
    p = Path(a.verdicts)
    if not p.exists():
        print(f"no verdicts file at {p}; run `veracite check` first", file=sys.stderr)
        return 2
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    acc = json.loads(Path(a.accuracy).read_text()) if a.accuracy else None
    meta = f"{len(rows)} claims from {p}; generated {_now().isoformat(timespec='seconds')}; commit {_git('rev-parse', '--short', 'HEAD') or 'unknown'}"
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_html(rows, acc, a.title, meta))
    print(f"wrote {out} ({len(rows)} claims{', with accuracy' if acc else ''})")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog="veracite", description=__doc__.splitlines()[0])
    ap.add_argument("--version", action="version", version=f"veracite {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="check every claim in a traces file")
    c.add_argument("traces")
    c.add_argument("--judge", choices=["recorded", "live"], default="recorded",
                   help="recorded: replay saved judge answers, no model (default); live: call claude -p")
    c.add_argument("--cache", default="data/recorded/judge_cache.jsonl")
    c.add_argument("--out", default="output/verdicts.jsonl")
    c.add_argument("--reports", default="reports")
    c.add_argument("--run-log", default="RUN_LOG.md")
    c.add_argument("--claude-cmd", default="claude")
    c.add_argument("--timeout", type=float, default=90)
    c.add_argument("--split", choices=["dev", "heldout"], help="check only this part of the frozen split")
    c.add_argument("--split-file", default="data/eval/split.json")
    c.add_argument("--no-subject-check", action="store_true",
                   help="skip the vehicle rule, for RAG apps whose chunks have no year/make/model")

    s = sub.add_parser("show", help="claim and cited passage side by side")
    s.add_argument("verdicts", nargs="?", default="output/verdicts.jsonl")
    s.add_argument("--id", help="a claim id (N02-c1) or a trace id (N02)")
    s.add_argument("--verdict", choices=sorted(VERDICTS))
    s.add_argument("--limit", type=int)
    s.add_argument("--width", type=int)

    r = sub.add_parser("report", help="self-contained HTML review report")
    r.add_argument("verdicts", nargs="?", default="output/verdicts.jsonl")
    r.add_argument("--accuracy", help="include an accuracy report, e.g. reports/accuracy_heldout.json")
    r.add_argument("--out", default="output/report.html")
    r.add_argument("--title", default="Veracite review report")

    a = ap.parse_args(argv)
    return {"check": lambda: cmd_check(a, argv), "show": lambda: cmd_show(a), "report": lambda: cmd_report(a)}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
