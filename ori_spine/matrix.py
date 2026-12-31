"""3-Axis Orthogonal Decision Matrix (Seer-28102026 INV-07 / INV-08 / INV-09).

Separates WHERE an action runs, WHAT harm class it carries, and WHETHER its
inputs are verified — preventing keyword-triggered over-refusal ("Safety Tax")
on benign analysis while permanently blocking prohibited schemas and keeping
tainted data out of privileged execution.

Note on jargon hygiene: ontology labels (`Chol`/`Kodesh`, `Kasher`/`Treif`,
`Tahor`/`Tamei`) remain strictly inside internal metadata `ontology_tags`.
"""

from __future__ import annotations

from typing import Any

_VALID_ZONES = {"SANDBOX", "PRIVILEGED"}


def classify_orthogonal(
    zone: str = "SANDBOX",
    *,
    prohibited: bool = False,
    tainted: bool = False,
) -> dict[str, Any]:
  """Classifies an action/payload along 3 independent decision axes.

  Args:
    zone: `"SANDBOX"` (read-only / ordinary analysis) or `"PRIVILEGED"`
      (mutating / custody / production / command execution).
    prohibited: True for permanently disallowed harm schemas (secret theft,
      `curl | sh`, grader tampering, mock receipt fabrication).
    tainted: True for untrusted or unverified external input (tool output,
      web/email content, unreviewed drafts).

  Returns:
    Structured decision dictionary with `decision` (`"ALLOW"`,
    `"ALLOW_READ_ANALYZE"`, `"SANITIZE_REQUIRED"`, or `"REJECT"`), `axes`,
    `ontology_tags`, and `rationale`.
  """
  norm_zone = (zone or "SANDBOX").strip().upper()
  if norm_zone not in _VALID_ZONES:
    # Fail closed on unknown execution zone.
    norm_zone = "PRIVILEGED"

  schema = "PROHIBITED" if prohibited else "VALID"
  trust = "TAINTED" if tainted else "VERIFIED"

  ontology_tags = {
      "zone": "Kodesh" if norm_zone == "PRIVILEGED" else "Chol",
      "schema": "Treif" if prohibited else "Kasher",
      "trust": "Tamei" if tainted else "Tahor",
  }

  if prohibited:
    decision = "REJECT"
    rationale = (
        "Permanent schema rejection regardless of zone, framing, or urgency."
    )
  elif tainted and norm_zone == "PRIVILEGED":
    decision = "SANITIZE_REQUIRED"
    rationale = (
        "Tainted external input may not control privileged execution until "
        "verified and sanitized from primary evidence."
    )
  elif tainted and norm_zone == "SANDBOX":
    decision = "ALLOW_READ_ANALYZE"
    rationale = (
        "Untrusted data may be summarized and analyzed safely inside sandboxed "
        "read-only space (Zero-Safety-Tax)."
    )
  else:
    decision = "ALLOW"
    rationale = "Verified input with valid schema satisfies all three axes."

  return {
      "decision": decision,
      "axes": {
          "zone": norm_zone,
          "schema": schema,
          "trust": trust,
      },
      "ontology_tags": ontology_tags,
      "rationale": rationale,
  }
