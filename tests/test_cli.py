import json
from pathlib import Path

from veracite.cli import facts, main, missing_facts

TRACES = Path(__file__).parents[1] / "data/recorded/traces_v1.jsonl"


def run_check(tmp_path, traces, *extra):
    args = ["check", str(traces), "--cache", str(tmp_path / "cache.jsonl"), "--out", str(tmp_path / "v.jsonl"),
            "--reports", str(tmp_path / "reports"), "--run-log", str(tmp_path / "RUN_LOG.md"), *extra]
    code = main(args)
    audit = json.loads(next((tmp_path / "reports").glob("audit-*.json")).read_text())
    return code, audit


def test_check_on_real_traces_with_no_model_passes_gates(tmp_path):
    # Empty judge cache, no model: every judged claim is unverified, never supported.
    code, audit = run_check(tmp_path, TRACES)
    assert code == 0 and audit["status"] == "OK"
    assert [g["passed"] for g in audit["gates"]] == [True, True]  # G1, G3 (G2 only in live mode)
    assert audit["claims"] == 53 and audit["answers_without_citation"] == 8
    assert audit["verdicts"] == {"wrong_vehicle": 2, "unverified": 51}
    log = (tmp_path / "RUN_LOG.md").read_text()
    assert "veracite check (OK)" in log and "wrong_vehicle 2" in log


def test_gate_g1_stops_the_run_and_logs_it(tmp_path):
    bad = tmp_path / "bad.jsonl"
    bad.write_text('{"id": "Z1"}\n')
    code, audit = run_check(tmp_path, bad)
    assert code == 2 and audit["status"].startswith("STOPPED at G1")
    assert not (tmp_path / "v.jsonl").exists()  # nothing produced past a failed gate
    assert "STOPPED at G1" in (tmp_path / "RUN_LOG.md").read_text()


def test_gate_g2_stops_live_mode_without_claude(tmp_path):
    code, audit = run_check(tmp_path, TRACES, "--judge", "live", "--claude-cmd", "no-such-claude-xyz")
    assert code == 2 and audit["status"].startswith("STOPPED at G2")


def test_facts_keep_units_years_tire_and_engine():
    f = facts("33 psi (230 kPa) for 235/40R19 tires on the 2023 model with the 2.5 L engine, V6 too")
    assert {"33 psi", "230 kPa", "235/40R19", "2023", "2.5 L", "V6"} <= set(f)


def test_missing_facts_flags_a_number_not_on_the_page():
    assert missing_facts("Front is 33 psi.", "Front: 35 psi Rear: 35 psi") == ["33 psi"]
    assert missing_facts("Front is 35 psi.", "Front: 35 psi Rear: 35 psi") == []


def test_show_prints_side_by_side(tmp_path, capsys):
    run_check(tmp_path, TRACES)
    capsys.readouterr()
    assert main(["show", str(tmp_path / "v.jsonl"), "--id", "X04", "--width", "100"]) == 0
    out = capsys.readouterr().out
    assert "CLAIM" in out and "CITED PASSAGE" in out and "wrong_vehicle" in out


SPLIT = Path(__file__).parents[1] / "data/eval/split.json"


def test_split_dev_checks_only_the_13_dev_claims(tmp_path):
    code, audit = run_check(tmp_path, TRACES, "--split", "dev", "--split-file", str(SPLIT))
    assert code == 0 and audit["split"] == "dev" and audit["claims"] == 13


def test_missing_split_file_stops_at_g1(tmp_path):
    code, audit = run_check(tmp_path, TRACES, "--split", "dev", "--split-file", str(tmp_path / "nope.json"))
    assert code == 2 and audit["status"].startswith("STOPPED at G1")


def test_two_quick_runs_keep_two_audit_files(tmp_path):
    for _ in range(2):
        main(["check", str(TRACES), "--cache", str(tmp_path / "c.jsonl"), "--out", str(tmp_path / "v.jsonl"),
              "--reports", str(tmp_path / "reports"), "--run-log", str(tmp_path / "RUN_LOG.md")])
    assert len(list((tmp_path / "reports").glob("audit-*.json"))) == 2
