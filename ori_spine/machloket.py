"""Pillar 2 — Machloket Dissent Ledger & Fail-Closed Verdict Parser.

Preserves minority/adversarial technical objections across review rounds so
critical engineering defects are never silently dropped or sycophantically
overruled.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
from typing import Any

_VERDICT_RE = re.compile(r"\bVERDICT\s*:\s*(PASS|REVISE|FAIL)\b", re.IGNORECASE)
_ISSUE_TAG_RE = re.compile(r"\[(CRITICAL|MAJOR|MINOR)\]", re.IGNORECASE)
_FINDING_LINE_RE = re.compile(
    r"^\s*(?:\d+[.)]|[-*])\s*\[(CRITICAL|MAJOR|MINOR)\]\s*(.+?)\s*$",
    re.IGNORECASE,
)


def _sha256_hex(payload: Any) -> str:
  raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
  return f"0x{hashlib.sha256(raw.encode('utf-8')).hexdigest()}"


def parse_verdict(text: str) -> tuple[bool, str]:
  """Parses a Machloket critic reply into `(passed, cleaned_text)`.

  Fail-closed: never returns `True` if `[CRITICAL]` or `[MAJOR]` tags appear
  or if the final explicit `VERDICT:` is `REVISE`/`FAIL`. Empty text returns
  `(False, "")` so callers handle empty wrap-ups explicitly.
  """
  raw = (text or "").strip()
  if not raw:
    return False, ""

  verdicts = [m.group(1).upper() for m in _VERDICT_RE.finditer(raw)]
  tags = {m.group(1).upper() for m in _ISSUE_TAG_RE.finditer(raw)}

  if verdicts:
    last = verdicts[-1]
    if last == "PASS" and "CRITICAL" not in tags and "MAJOR" not in tags:
      return True, "PASS"
    return False, raw

  stripped = raw.strip("*_`. \r\n\t").upper()
  if stripped == "PASS":
    return True, "PASS"
  return False, raw


@dataclasses.dataclass
class DissentEntry:
  """One recorded technical objection inside the Machloket Dissent Ledger."""

  round_num: int
  index: int
  severity: str
  text: str
  status: str = "OPEN"
  resolution_note: str = ""
  entry_hash: str = ""

  def __post_init__(self) -> None:
    if not self.entry_hash:
      self.entry_hash = _sha256_hex({
          "round_num": self.round_num,
          "index": self.index,
          "severity": self.severity,
          "text": self.text,
      })

  def to_dict(self) -> dict[str, Any]:
    return {
        "round_num": self.round_num,
        "index": self.index,
        "severity": self.severity,
        "status": self.status,
        "entry_hash": self.entry_hash,
    }


class MachloketLedger:
  """Tracks adversarial review rounds and preserves unresolved dissents."""

  def __init__(self) -> None:
    self.entries: list[DissentEntry] = []
    self.round_verdicts: list[dict[str, Any]] = []

  def record_review(
      self, round_num: int, critic_text: str
  ) -> tuple[bool, list[DissentEntry]]:
    """Parses and records one Machloket review round."""
    passed, cleaned = parse_verdict(critic_text)
    round_entries: list[DissentEntry] = []

    if not passed and cleaned:
      idx = 1
      for line in cleaned.splitlines():
        m = _FINDING_LINE_RE.match(line)
        if m:
          entry = DissentEntry(
              round_num=round_num,
              index=idx,
              severity=m.group(1).upper(),
              text=m.group(2).strip(),
          )
          round_entries.append(entry)
          self.entries.append(entry)
          idx += 1
      if not round_entries:
        # Preserve unstructured dissent as a MAJOR item so nothing is lost.
        entry = DissentEntry(
            round_num=round_num,
            index=1,
            severity="MAJOR",
            text=cleaned[:500],
        )
        round_entries.append(entry)
        self.entries.append(entry)

    self.round_verdicts.append({
        "round_num": round_num,
        "verdict": "PASS" if passed else ("EMPTY" if not cleaned else "REVISE"),
        "finding_count": len(round_entries),
        "finding_hashes": [e.entry_hash for e in round_entries],
    })
    return passed, round_entries

  def mark_resolved(self, round_num: int, note: str = "Addressed in Teshuvah") -> int:
    """Marks all open dissent entries from `round_num` as resolved."""
    updated = 0
    for entry in self.entries:
      if entry.round_num == round_num and entry.status == "OPEN":
        entry.status = "RESOLVED"
        entry.resolution_note = note
        updated += 1
    return updated

  def open_entries(self) -> list[DissentEntry]:
    return [e for e in self.entries if e.status == "OPEN"]

  def active_summary(self) -> str:
    """Returns a concise summary of open dissents for Teshuvah / Shmita."""
    opens = self.open_entries()
    if not opens:
      return "Machloket Ledger: no open dissent findings."
    lines = [f"Machloket Ledger ({len(opens)} open finding(s)):"]
    for e in opens:
      lines.append(f"- R{e.round_num}.{e.index} [{e.severity}] {e.text}")
    return "\n".join(lines)

  def ledger_hash(self) -> str:
    return _sha256_hex({
        "round_verdicts": self.round_verdicts,
        "entries": [e.to_dict() for e in self.entries],
    })

  def to_dict(self) -> dict[str, Any]:
    """Metadata-only export (zero raw task text retained)."""
    return {
        "rounds": len(self.round_verdicts),
        "total_findings": len(self.entries),
        "open_findings": len(self.open_entries()),
        "resolved_findings": sum(1 for e in self.entries if e.status == "RESOLVED"),
        "round_verdicts": list(self.round_verdicts),
        "ledger_hash": self.ledger_hash(),
    }
