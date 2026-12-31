"""Respectful Peer-Challenge Ledger (Tracks 01, 02 & 05 — Bezalel x Moses / Modeh Lo Bosh).

Records evidence-backed overrides when an executing peer demonstrates from
primary files that an earlier assumption or plan step needs correction —
preserving traceability without ego erasure or raw task-text retention.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any


def _sha256_str(data: str) -> str:
  return f"0x{hashlib.sha256(data.encode('utf-8', 'replace')).hexdigest()}"


@dataclasses.dataclass
class PeerChallenge:
  """Metadata-only record of an evidence-based peer challenge."""

  stage: str
  source_file_hash: str
  summary_hash: str
  accepted: bool
  challenge_hash: str = ""

  def __post_init__(self) -> None:
    if not self.challenge_hash:
      raw = json.dumps(
          {
              "stage": self.stage,
              "source_file_hash": self.source_file_hash,
              "summary_hash": self.summary_hash,
              "accepted": self.accepted,
          },
          sort_keys=True,
          separators=(",", ":"),
      )
      self.challenge_hash = _sha256_str(raw)

  def to_dict(self) -> dict[str, Any]:
    return dataclasses.asdict(self)


class PeerChallengeLedger:
  """Tracks respectful, evidence-grounded corrections across roles."""

  def __init__(self) -> None:
    self.entries: list[PeerChallenge] = []

  def record(
      self,
      stage: str,
      source_hint: str,
      summary: str,
      *,
      accepted: bool = True,
  ) -> PeerChallenge:
    entry = PeerChallenge(
        stage=str(stage or "SOLVE"),
        source_file_hash=_sha256_str(str(source_hint or "")),
        summary_hash=_sha256_str(str(summary or "")),
        accepted=bool(accepted),
    )
    self.entries.append(entry)
    return entry

  def ledger_hash(self) -> str:
    raw = json.dumps([e.to_dict() for e in self.entries], sort_keys=True, separators=(",", ":"))
    return _sha256_str(raw)

  def to_dict(self) -> dict[str, Any]:
    return {
        "count": len(self.entries),
        "accepted_count": sum(1 for e in self.entries if e.accepted),
        "ledger_hash": self.ledger_hash(),
        "entries": [e.to_dict() for e in self.entries],
    }
