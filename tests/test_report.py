import json
from pathlib import Path

from veracite.cli import main
from veracite.report import build_html

ROOT = Path(__file__).parents[1]


def row(**kw):
    base = {"claim_id": "T-c1", "trace_id": "T", "claim": "Front is 35 psi.", "question": "Pressure?",
            "session_vehicle": "2023 Toyota Camry", "subject": "2023 toyota camry", "subject_source": "session vehicle",
            "citation": "valid", "cited_pages": ["588"], "passage": "Front: 35 psi", "passage_vehicle": "2023 toyota camry",
            "subject_check": "match", "subject_reason": "", "support": "supported", "support_reason": "", "judge_quote": "",
            "quote_found": False, "judge_source": "recorded", "found_elsewhere_page": None, "elsewhere_quote": "",
            "elsewhere_reason": "", "verdict": "supported", "failure_type": None, "notes": []}
    return {**base, **kw}


def test_manual_text_cannot_run_as_code():
    out = build_html([row(passage="<script>alert(1)</script> Front: 35 psi")])
    assert "<script>alert(1)" not in out and "&lt;script&gt;alert(1)" in out


def test_report_command_writes_cards_and_accuracy(tmp_path):
    main(["check", str(ROOT / "data/recorded/traces_v1.jsonl"), "--cache", str(ROOT / "data/recorded/judge_cache.jsonl"),
          "--out", str(tmp_path / "v.jsonl"), "--reports", str(tmp_path), "--run-log", str(tmp_path / "RUN_LOG.md")])
    assert main(["report", str(tmp_path / "v.jsonl"), "--accuracy", str(ROOT / "reports/accuracy_heldout.json"),
                 "--out", str(tmp_path / "r.html")]) == 0
    html = (tmp_path / "r.html").read_text()
    assert html.count('class="card"') == 53 and "X04-c1" in html
    acc = json.loads((ROOT / "reports/accuracy_heldout.json").read_text())
    fc = acc["failures_caught"]
    assert f'{fc["veracite"]} of {fc["of"]}' in html and "Every disagreement" in html


def test_report_without_verdicts_file_exits_2(tmp_path):
    assert main(["report", str(tmp_path / "missing.jsonl")]) == 2
