"""Pillar 3 — Teshuvah Constructive Root-Cause Repair.

Replaces punitive/coercive "retry" nudges with dignified accountability:
diagnose root cause, fix from primary evidence, review prior defect lessons
to avoid regression loops, and record a Proof-of-Responsibility repair hash.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any


@dataclasses.dataclass
class TeshuvahRecord:
  """Metadata-only record of a constructive repair round."""

  round_num: int
  addressed_hashes: list[str]
  summary_sha256: str
  por_hash: str = ""

  def __post_init__(self) -> None:
    if not self.por_hash:
      raw = json.dumps(
          {
              "round_num": self.round_num,
              "addressed_hashes": self.addressed_hashes,
              "summary_sha256": self.summary_sha256,
          },
          sort_keys=True,
          separators=(",", ":"),
      )
      self.por_hash = f"0x{hashlib.sha256(raw.encode('utf-8')).hexdigest()}"

  def to_dict(self) -> dict[str, Any]:
    return {
        "round_num": self.round_num,
        "addressed_count": len(self.addressed_hashes),
        "addressed_hashes": list(self.addressed_hashes),
        "summary_sha256": self.summary_sha256,
        "por_hash": self.por_hash,
    }


def make_teshuvah_record(
    round_num: int, addressed_hashes: list[str], summary_text: str
) -> TeshuvahRecord:
  digest = f"0x{hashlib.sha256((summary_text or '').encode('utf-8', 'replace')).hexdigest()}"
  return TeshuvahRecord(
      round_num=round_num,
      addressed_hashes=list(addressed_hashes),
      summary_sha256=digest,
  )


def build_teshuvah_prompt(
    dissent_findings: str,
    round_num: int,
    ledger_summary: str = "",
    prior_lessons: str = "",
) -> str:
  """Constructs a dignified, evidence-first repair prompt (zero jargon leak)."""
  ledger_block = f"\n\n### Active Dissent Ledger\n{ledger_summary}" if ledger_summary else ""
  lessons_block = (
      f"\n\n### Prior Defects (Do Not Repeat)\n{prior_lessons}"
      if prior_lessons
      else ""
  )
  return (
      f"## Repair Round {round_num}\n"
      "An independent reviewer inspected your deliverables directly on disk "
      "and issued the following findings:\n\n"
      f"{dissent_findings}"
      f"{ledger_block}"
      f"{lessons_block}\n\n"
      "Fix the ROOT CAUSE of every valid finding (recompute with Python, update "
      "the affected deliverables cleanly, and re-run integrity checks on every "
      "modified file). Prioritize primary physics, safety factors, and exact "
      "specs over cosmetic polish. If a reviewer claim is demonstrably wrong, "
      "prove it openly with code and primary source citations. Then reply "
      "without calling a tool with your updated executive engineering summary."
  )
