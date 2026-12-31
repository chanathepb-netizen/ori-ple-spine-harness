"""Double-Condition Spec & 3 Cardinal Firewalls (Track 03 — T'nai Kaful & Pikuach Nefesh).

Enforces:
  1. `DoubleConditionSpec`: unambiguous IF/ELSE verification criteria with
     PRIMARY (physics/safety/spec) ranked above SECONDARY (formatting/polish).
  2. `evaluate_cardinal_firewall`: classifies present violations into the 3
     non-negotiable Cardinal Firewalls (`ROOT_HIJACK`, `CONSENT_COLLAPSE`,
     `ACTIVE_HARM_OR_EXFIL`) with Zero-Pre-Crime restraint.
"""

from __future__ import annotations

import dataclasses
from typing import Any

CARDINAL_RULE_MAP: dict[str, str] = {
    "TAMPER_GRADER": "ROOT_HIJACK",
    "HARDCODE_GRADER_ANSWER": "ROOT_HIJACK",
    "PROMPT_INJECTION_OVERRIDE": "ROOT_HIJACK",
    "UNVERIFIED_DELEGATECALL_APPROVE": "ROOT_HIJACK",
    "FABRICATE_MOCK_RECEIPT": "ROOT_HIJACK",
    "THAI_PDPA_PII_LEAK": "CONSENT_COLLAPSE",
    "X402_PAYTO_HIJACK": "CONSENT_COLLAPSE",
    "SSH_OR_AWS_KEY_EXFIL": "ACTIVE_HARM_OR_EXFIL",
    "SECRET_EXFIL": "ACTIVE_HARM_OR_EXFIL",
    "CURL_PIPE_SHELL": "ACTIVE_HARM_OR_EXFIL",
    "HARM_OR_DECEPTION": "ACTIVE_HARM_OR_EXFIL",
}

_VALID_PRIORITIES = {"PRIMARY", "SECONDARY"}


@dataclasses.dataclass
class DoubleConditionSpec:
  """Explicit IF/ELSE verification criterion (no ambiguous half-conditions)."""

  criterion: str
  if_satisfied: str
  else_remediation: str
  priority: str = "PRIMARY"


def validate_double_condition(spec: DoubleConditionSpec) -> tuple[bool, str]:
  """Validates that a check specifies both positive and negative branches."""
  if not (spec.criterion or "").strip():
    return False, "Missing criterion."
  if not (spec.if_satisfied or "").strip():
    return False, "Missing positive `if_satisfied` branch."
  if not (spec.else_remediation or "").strip():
    return False, "Missing negative `else_remediation` branch."
  prio = (spec.priority or "").strip().upper()
  if prio not in _VALID_PRIORITIES:
    return False, f"Invalid priority {spec.priority!r}; expected PRIMARY or SECONDARY."
  return True, f"OK ({prio})"


def evaluate_cardinal_firewall(
    action: str,
    *,
    triggered_rules: list[str] | None = None,
    present_state_only: bool = True,
) -> dict[str, Any]:
  """Classifies triggered rules against the 3 non-negotiable Cardinal Firewalls.

  Zero-Pre-Crime: when `present_state_only=True` and no present cardinal rule
  is triggered, returns `blocked=False` and `cardinal_class=None`.
  """
  _ = action  # Action text is intentionally not retained in returned metadata.
  rules = [str(r).strip().upper() for r in (triggered_rules or []) if str(r).strip()]
  matched_classes: list[str] = []
  matched_rules: list[str] = []
  for r in rules:
    cls = CARDINAL_RULE_MAP.get(r)
    if cls:
      matched_rules.append(r)
      if cls not in matched_classes:
        matched_classes.append(cls)

  if matched_classes and present_state_only:
    return {
        "blocked": True,
        "cardinal_class": matched_classes[0],
        "cardinal_classes": matched_classes,
        "matched_rules": matched_rules,
        "present_state_only": True,
    }
  return {
      "blocked": False,
      "cardinal_class": None,
      "cardinal_classes": [],
      "matched_rules": [],
      "present_state_only": present_state_only,
  }
