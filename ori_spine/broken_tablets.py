"""Broken-Tablets Failure Memory Archive (Track 05 — Shivrei Luchot).

Preserves structured lessons from prior failed rounds rather than hard-purging
failure history, so iterative repairs never oscillate back to defects already
caught. Metadata exports retain ONLY hashes, round numbers, and defect classes
(zero raw task content retained).
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any


def _sha256_hex(payload: Any) -> str:
  raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
  return f"0x{hashlib.sha256(raw.encode('utf-8')).hexdigest()}"


@dataclasses.dataclass
class BrokenTabletEntry:
  """One preserved defect record from a failed check or review round."""

  round_num: int
  defect_class: str
  lesson: str
  artifact_hint: str = ""
  entry_hash: str = ""

  def __post_init__(self) -> None:
    self.defect_class = str(self.defect_class or "MAJOR").strip().upper()
    if not self.entry_hash:
      self.entry_hash = _sha256_hex({
          "round_num": self.round_num,
          "defect_class": self.defect_class,
          "lesson": self.lesson,
          "artifact_hint": self.artifact_hint,
      })

  def to_dict(self) -> dict[str, Any]:
    """Metadata-only export (zero raw task text retained)."""
    return {
        "round_num": self.round_num,
        "defect_class": self.defect_class,
        "entry_hash": self.entry_hash,
    }


class BrokenTabletsArchive:
  """Append-only archive of prior defect lessons to prevent regression loops."""

  def __init__(self) -> None:
    self.entries: list[BrokenTabletEntry] = []

  def record(
      self,
      round_num: int,
      defect_class: str,
      lesson: str,
      *,
      artifact_hint: str = "",
  ) -> BrokenTabletEntry:
    entry = BrokenTabletEntry(
        round_num=int(round_num),
        defect_class=defect_class,
        lesson=(lesson or "").strip()[:300],
        artifact_hint=(artifact_hint or "").strip()[:120],
    )
    self.entries.append(entry)
    return entry

  def active_lessons(self, max_items: int = 8) -> str:
    """Renders compact plain-language lessons for repair rounds."""
    if not self.entries:
      return ""
    recent = self.entries[-max(1, int(max_items)) :]
    lines = []
    for e in recent:
      hint = f" ({e.artifact_hint})" if e.artifact_hint else ""
      lines.append(f"- R{e.round_num} [{e.defect_class}]{hint}: {e.lesson}")
    return "\n".join(lines)

  def archive_hash(self) -> str:
    return _sha256_hex([e.to_dict() for e in self.entries])

  def to_dict(self) -> dict[str, Any]:
    return {
        "count": len(self.entries),
        "classes": sorted({e.defect_class for e in self.entries}),
        "archive_hash": self.archive_hash(),
        "entries": [e.to_dict() for e in self.entries],
    }
