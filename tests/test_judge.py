import json
import sys

import pytest

from veracite.judge import (ClaudeCLIJudge, JudgeBadOutput, JudgeTimeout, JudgeUnavailable,
                            RecordedJudge, RecordingJudge, cache_key, child_env, parse_reply)

PASSAGE = "Spare: 60 psi (420 kPa, 4.2 kgf/cm2 or bar)"
GOOD = '{"label": "supported", "quote": "Spare: 60 psi", "reason": "states 60 psi"}'


def fake(reply_python):
    """A stand-in for `claude -p`: runs a tiny Python program instead of a model."""
    return ClaudeCLIJudge(cmd=(sys.executable, "-c", reply_python), timeout=5)


def test_parses_valid_json_and_finds_quote():
    r = parse_reply(GOOD, PASSAGE, "live")
    assert r.label == "supported" and r.quote_found


def test_parses_json_inside_code_fences():
    r = parse_reply("```json\n" + GOOD + "\n```", PASSAGE, "live")
    assert r.label == "supported"


def test_unknown_label_is_bad_output():
    with pytest.raises(JudgeBadOutput):
        parse_reply('{"label": "probably", "quote": "", "reason": ""}', PASSAGE, "live")


def test_garbage_is_bad_output():
    with pytest.raises(JudgeBadOutput):
        parse_reply("Sure! The claim looks fine.", PASSAGE, "live")


def test_quote_not_in_passage_is_flagged():
    r = parse_reply('{"label": "supported", "quote": "Spare: 65 psi", "reason": "x"}', PASSAGE, "live")
    assert r.label == "supported" and not r.quote_found


def test_live_judge_with_fake_command():
    r = fake(f"print({GOOD!r})").judge("The spare is 60 psi.", PASSAGE, "2023 Toyota Camry", "586")
    assert r.source == "live" and r.label == "supported"


def test_timeout_raises_judge_timeout():
    j = ClaudeCLIJudge(cmd=(sys.executable, "-c", "import time; time.sleep(5)"), timeout=0.5)
    with pytest.raises(JudgeTimeout):
        j.judge("c", PASSAGE, "v", "1")


def test_missing_command_is_unavailable():
    with pytest.raises(JudgeUnavailable):
        ClaudeCLIJudge(cmd=("definitely-not-a-real-command-xyz",)).judge("c", PASSAGE, "v", "1")


def test_child_env_never_carries_an_api_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "dummy-not-a-real-key")
    assert "ANTHROPIC_API_KEY" not in child_env()


def test_recorded_judge_miss_is_unavailable(tmp_path):
    with pytest.raises(JudgeUnavailable):
        RecordedJudge(tmp_path / "none.jsonl").judge("c", PASSAGE, "v", "1")


def test_recording_judge_calls_live_once_then_replays(tmp_path):
    path = tmp_path / "cache.jsonl"
    rj = RecordingJudge(fake(f"print({GOOD!r})"), path)
    first = rj.judge("The spare is 60 psi.", PASSAGE, "2023 Toyota Camry", "586")
    second = rj.judge("The spare is 60 psi.", PASSAGE, "2023 Toyota Camry", "586")
    assert first.source == "live" and second.source == "recorded"
    lines = path.read_text().splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["key"] == cache_key("The spare is 60 psi.", PASSAGE)
    # a fresh RecordedJudge (like the clean-machine audit) replays it with no model
    assert RecordedJudge(path).judge("The spare is 60 psi.", PASSAGE, "x", "586").label == "supported"
