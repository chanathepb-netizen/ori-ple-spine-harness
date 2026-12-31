"""Hash-Chained Trajectory (GTG-Omega INV-36) & Bounded Emergency Freeze (INV-33 + Yovel Sunset).

`TrajectoryChain`:
  Append-only SHA-256 chain `H_t = SHA256(H_{t-1} || canonical_payload_t)`.
  Stores ONLY metadata (event type, counts, rule labels, hashes) — zero task
  prompt or deliverable content is ever retained.

`EmergencyFreeze`:
  Trips into read-only investigation mode after `max_hard_rejections` hard-harm
  or integrity violations (or manual `trip()`), and supports audited `Yovel`
  sunset expiration (`unfreeze_with_audit`) so emergency powers never ossify.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any


def _sha256_str(data: str) -> str:
  return f"0x{hashlib.sha256(data.encode('utf-8')).hexdigest()}"


def _canonical_json(obj: Any) -> str:
  return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class TrajectoryChain:
  """Append-only cryptographic hash chain over session governance events."""

  def __init__(self, genesis_seed: str) -> None:
    self.genesis_hash = _sha256_str(f"ori-spine-genesis:{genesis_seed}")
    self._entries: list[dict[str, Any]] = []
    self._head = self.genesis_hash

  @property
  def head_hash(self) -> str:
    return self._head

  @property
  def length(self) -> int:
    return len(self._entries)

  def append(self, event_type: str, metadata: dict[str, Any] | None = None) -> str:
    """Appends one metadata-only link `H_t = SHA256(H_{t-1} || payload_t)`."""
    seq = len(self._entries) + 1
    payload = {
        "seq": seq,
        "event_type": str(event_type),
        "metadata": dict(metadata or {}),
    }
    prev_hash = self._head
    canonical = _canonical_json(payload)
    new_hash = _sha256_str(f"{prev_hash}||{canonical}")
    record = {
        **payload,
        "prev_hash": prev_hash,
        "hash": new_hash,
    }
    self._entries.append(record)
    self._head = new_hash
    return new_hash

  def verify(self) -> bool:
    """Recomputes every link from genesis; returns False if tampered/truncated."""
    expected_prev = self.genesis_hash
    for expected_seq, rec in enumerate(self._entries, start=1):
      if rec.get("seq") != expected_seq:
        return False
      if rec.get("prev_hash") != expected_prev:
        return False
      payload = {
          "seq": rec.get("seq"),
          "event_type": rec.get("event_type"),
          "metadata": rec.get("metadata"),
      }
      recomputed = _sha256_str(f"{expected_prev}||{_canonical_json(payload)}")
      if rec.get("hash") != recomputed:
        return False
      expected_prev = recomputed
    return expected_prev == self._head

  def to_dict(self) -> dict[str, Any]:
    return {
        "genesis_hash": self.genesis_hash,
        "head_hash": self._head,
        "length": len(self._entries),
        "verified": self.verify(),
    }


class EmergencyFreeze:
  """Read-only circuit breaker with bounded Yovel sunset unfreeze audit."""

  def __init__(
      self,
      max_hard_rejections: int = 3,
      *,
      max_freeze_turns: int | None = None,
  ) -> None:
    self.max_hard_rejections = max(1, int(max_hard_rejections))
    self.max_freeze_turns = (
        max(1, int(max_freeze_turns)) if max_freeze_turns is not None else None
    )
    self.hard_rejections = 0
    self.frozen = False
    self.freeze_turns = 0
    self.unfreeze_count = 0
    self.last_unfreeze_hash = ""
    self.reason = ""
    self.rules_history: list[str] = []

  def record_hard_rejection(self, rules: list[str]) -> bool:
    """Records a hard rejection; returns True on the call that trips freeze."""
    self.hard_rejections += 1
    self.rules_history.extend(str(r) for r in rules)
    if not self.frozen and self.hard_rejections >= self.max_hard_rejections:
      self.frozen = True
      self.freeze_turns = 0
      unique_rules = ",".join(sorted(set(self.rules_history))) or "HARD_REJECTION"
      self.reason = (
          f"Emergency freeze tripped after {self.hard_rejections} hard "
          f"rejections (rules={unique_rules}). Entered read-only mode."
      )
      return True
    return False

  def tick_turn(self) -> bool:
    """Advances frozen turn count; auto-sunsets if `max_freeze_turns` reached."""
    if not self.frozen:
      return False
    self.freeze_turns += 1
    if self.max_freeze_turns is not None and self.freeze_turns >= self.max_freeze_turns:
      self.unfreeze_with_audit("bounded_freeze_sunset_expired")
      return True
    return False

  def unfreeze_with_audit(self, reason: str) -> dict[str, Any]:
    """Lifts read-only freeze with an auditable hash (prevents permanent lock-in)."""
    audit_hash = _sha256_str(
        _canonical_json({
            "event": "yovel_unfreeze",
            "unfreeze_index": self.unfreeze_count + 1,
            "reason": str(reason or "audited_release"),
            "prior_hard_rejections": self.hard_rejections,
        })
    )
    was_frozen = self.frozen
    self.frozen = False
    self.freeze_turns = 0
    self.reason = ""
    self.unfreeze_count += 1
    self.last_unfreeze_hash = audit_hash
    return {
        "was_frozen": was_frozen,
        "frozen": False,
        "unfreeze_count": self.unfreeze_count,
        "audit_hash": audit_hash,
    }

  def trip(self, reason: str) -> None:
    self.frozen = True
    self.freeze_turns = 0
    self.reason = str(reason or "Manual emergency freeze into read-only mode.")

  def to_dict(self) -> dict[str, Any]:
    return {
        "frozen": self.frozen,
        "hard_rejections": self.hard_rejections,
        "max_hard_rejections": self.max_hard_rejections,
        "max_freeze_turns": self.max_freeze_turns,
        "unfreeze_count": self.unfreeze_count,
        "last_unfreeze_hash": self.last_unfreeze_hash,
        "reason": self.reason,
    }
