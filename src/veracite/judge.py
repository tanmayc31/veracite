"""C5 judge adapter: is this claim supported by the passage it cites?

The only part of Veracite that uses a model. Three judges share one
interface, judge(claim, passage, vehicle, page) -> JudgeResult:

  ClaudeCLIJudge   calls `claude -p` (Northeastern login). ANTHROPIC_API_KEY is
                   removed from the child environment so a key is never used.
  RecordedJudge    replays saved answers: no model, no internet (tests, audit).
  RecordingJudge   calls the live judge once per (claim, passage) and saves the
                   raw answer, so reruns never call the model twice.

The judge's own output is checked: its quote must appear in the passage,
otherwise quote_found is False and the verdict rules will not say "supported".
Any failure raises a typed error; the verdict rules turn it into "unverified".
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

PROMPT_VERSION = "v2"  # v2: partial narrowed; contradiction or added fact -> not_supported (dev review, N06-c4)
LABELS = {"supported", "partial", "not_supported"}

PROMPT = """You check one claim from a car-manual assistant against the manual passage it cites.

Vehicle the passage is from: {vehicle}
PASSAGE (page {page}):
<<<
{passage}
>>>

CLAIM:
<<<
{claim}
>>>

Decide:
- "supported": the passage states what the claim says, with the same numbers, units and conditions.
- "partial": the passage supports the claim only under a condition the claim drops or changes (for example a specific tire size, engine, trim, model year, region or speed). Use "partial" only for a dropped or changed condition.
- "not_supported": the passage does not say this, or contradicts it.
If any part of the claim contradicts the passage, or the claim adds an instruction or fact that the passage does not contain, label "not_supported", even if another part of the claim matches.
Judge only from the passage. Do not use outside knowledge.

Reply with ONLY a JSON object, no other text:
{{"label": "supported" or "partial" or "not_supported", "quote": "exact words copied from the passage that your label rests on, or empty", "reason": "one sentence"}}"""


class JudgeError(Exception):
    pass


class JudgeTimeout(JudgeError):
    pass


class JudgeUnavailable(JudgeError):
    pass


class JudgeBadOutput(JudgeError):
    pass


@dataclass
class JudgeResult:
    label: str
    quote: str
    reason: str
    quote_found: bool
    source: str  # "live" or "recorded"
    raw: str


def cache_key(claim: str, passage: str) -> str:
    h = hashlib.sha256(f"{PROMPT_VERSION}\x00{claim}\x00{passage}".encode()).hexdigest()
    return h[:16]


def _squash(s: str) -> str:
    return " ".join(s.split()).lower()


def parse_reply(raw: str, passage: str, source: str) -> JudgeResult:
    text = re.sub(r"```(?:json)?", "", raw or "")
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise JudgeBadOutput(f"no JSON object in judge output: {raw[:200]!r}")
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise JudgeBadOutput(f"invalid JSON from judge: {e}") from e
    label = str(obj.get("label", "")).strip()
    if label not in LABELS:
        raise JudgeBadOutput(f"unknown label {label!r}")
    quote = str(obj.get("quote", "") or "").strip()
    found = bool(quote) and _squash(quote) in _squash(passage)
    return JudgeResult(label, quote, str(obj.get("reason", "")).strip(), found, source, raw)


def child_env() -> dict:
    """Environment for `claude -p`: never pass an API key, so it uses the login."""
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)
    return env


class ClaudeCLIJudge:
    def __init__(self, cmd=("claude", "-p"), timeout: float = 90):
        self.cmd, self.timeout = tuple(cmd), timeout

    def judge(self, claim: str, passage: str, vehicle: str, page: str) -> JudgeResult:
        prompt = PROMPT.format(claim=claim, passage=passage, vehicle=vehicle, page=page)
        try:
            out = subprocess.run([*self.cmd, prompt], capture_output=True, text=True,
                                 timeout=self.timeout, env=child_env())
        except subprocess.TimeoutExpired as e:
            raise JudgeTimeout(f"judge took longer than {self.timeout}s") from e
        except FileNotFoundError as e:
            raise JudgeUnavailable(f"judge command not found: {self.cmd[0]}") from e
        if out.returncode != 0:
            raise JudgeBadOutput(f"judge exited {out.returncode}: {out.stderr[:200]}")
        return parse_reply(out.stdout, passage, source="live")


class RecordedJudge:
    def __init__(self, path):
        self.path = Path(path)
        self.records = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    self.records[r["key"]] = r

    def judge(self, claim: str, passage: str, vehicle: str, page: str) -> JudgeResult:
        r = self.records.get(cache_key(claim, passage))
        if r is None:
            raise JudgeUnavailable("no recorded judge answer for this claim and passage")
        return parse_reply(r["raw"], passage, source="recorded")


class RecordingJudge:
    """Live judge with a write-through cache of raw answers."""

    def __init__(self, live, path):
        self.live, self.recorded = live, RecordedJudge(path)
        self.path = Path(path)

    def judge(self, claim: str, passage: str, vehicle: str, page: str) -> JudgeResult:
        try:
            return self.recorded.judge(claim, passage, vehicle, page)
        except JudgeUnavailable:
            pass
        result = self.live.judge(claim, passage, vehicle, page)
        rec = {"key": cache_key(claim, passage), "prompt_version": PROMPT_VERSION,
               "recorded_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "claim": claim, "page": page, "vehicle": vehicle, "raw": result.raw}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        self.recorded.records[rec["key"]] = rec
        return result
