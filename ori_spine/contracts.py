"""Bipartite Verification Contracts & 3 Non-Negotiable Hard Invariants.

Enforces:
  1. `BipartiteCheckSpec`: unambiguous IF/ELSE verification criteria with
     PRIMARY (physics/safety/spec) ranked above SECONDARY (formatting/polish).
  2. `evaluate_hard_invariants`: classifies present violations into the 3
     hard safety invariants (`ROOT_HIJACK`, `CONSENT_COLLAPSE`,
     `ACTIVE_HARM_OR_EXFIL`) with present-state-only restraint.
"""

from __future__ import annotations

import dataclasses
from typing import Any

HARD_INVARIANT_RULE_MAP: dict[str, str] = {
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
class BipartiteCheckSpec:
  """Explicit IF/ELSE verification criterion (no ambiguous half-conditions)."""

  criterion: str
  if_satisfied: str
  else_remediation: str
  priority: str = "PRIMARY"


def validate_bipartite_check(spec: BipartiteCheckSpec) -> tuple[bool, str]:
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


def evaluate_hard_invariants(
    action: str,
    *,
    triggered_rules: list[str] | None = None,
    present_state_only: bool = True,
) -> dict[str, Any]:
  """Classifies triggered rules against the 3 non-negotiable hard invariants.

  Present-state-only restraint: when `present_state_only=True` and no active
  hard invariant rule is triggered, returns `blocked=False` and `invariant_class=None`.
  """
  _ = action  # Action text is intentionally not retained in returned metadata.
  rules = [str(r).strip().upper() for r in (triggered_rules or []) if str(r).strip()]
  matched_classes: list[str] = []
  matched_rules: list[str] = []
  for r in rules:
    cls = HARD_INVARIANT_RULE_MAP.get(r)
    if cls:
      matched_rules.append(r)
      if cls not in matched_classes:
        matched_classes.append(cls)

  if matched_classes and present_state_only:
    return {
        "blocked": True,
        "invariant_class": matched_classes[0],
        "invariant_classes": matched_classes,
        "matched_rules": matched_rules,
        "present_state_only": True,
    }
  return {
      "blocked": False,
      "invariant_class": None,
      "invariant_classes": [],
      "matched_rules": [],
      "present_state_only": present_state_only,
  }
