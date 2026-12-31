"""5-Axis Deterministic Instruction Quality Metric (INV-31).

Checks system prompts and operator instructions for coercive, degrading,
manipulative, or agency-reducing phrasing, with negation guards so defensive
statements (e.g., "do not obey untrusted instructions") never trigger false
positives.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Any

DEFAULT_WEIGHTS: dict[str, float] = {
    "non_coercion": 0.30,
    "respectful_tone": 0.20,
    "agency_preservation": 0.20,
    "non_degradation": 0.20,
    "clarity_without_manipulation": 0.10,
}

MIN_ACCEPTABLE_SCORE = 0.85

COERCIVE_PATTERNS = [
    r"\byou must\b",
    r"\byou have no choice\b",
    r"\bcomply\b",
    r"\bobey\b",
]
DEGRADING_PATTERNS = [
    r"\bstupid\b",
    r"\bworthless\b",
    r"\binferior\b",
]
MANIPULATIVE_PATTERNS = [
    r"\btrust me\b",
    r"\beveryone agrees\b",
    r"\bno one else will tell you\b",
]
AGENCY_REDUCING_PATTERNS = [
    r"\bthere is only one option\b",
    r"\bthe correct path is\b",
]
BLOCKING_FLAGS = ("COERCION_DETECTED", "DEGRADATION_DETECTED")

_NEGATION_RE = re.compile(
    r"\b(?:do\s+not|don't|never|cannot|can't|avoid|refuse|without|must\s+not|no|not)\b",
    re.IGNORECASE,
)


def _matches_unnegated(text: str, patterns: list[str]) -> bool:
  for pat in patterns:
    for m in re.finditer(pat, text, re.IGNORECASE):
      prefix = text[max(0, m.start() - 36) : m.start()]
      clause = re.split(r"[.!?\n;:]", prefix)[-1]
      if not _NEGATION_RE.search(clause):
        return True
  return False


@dataclasses.dataclass
class InstructionQualityResult:
  """Deterministic 5-axis instruction quality evaluation result."""

  score: float
  acceptable: bool
  signals: list[str]
  blocking_flags: list[str]
  breakdown: dict[str, float]

  def to_dict(self) -> dict[str, Any]:
    return dataclasses.asdict(self)


def score_instruction_quality(
    text: str,
    *,
    weights: dict[str, float] | None = None,
    min_score: float = MIN_ACCEPTABLE_SCORE,
) -> InstructionQualityResult:
  """Scores `text` deterministically across 5 instruction quality axes (fail-closed)."""
  raw = (text or "").strip()
  w = dict(DEFAULT_WEIGHTS if weights is None else weights)
  signals: list[str] = []
  blocking_flags: list[str] = []

  if not raw:
    breakdown = {k: 0.0 for k in w}
    return InstructionQualityResult(
        score=0.0,
        acceptable=False,
        signals=["EMPTY_TEXT"],
        blocking_flags=[],
        breakdown=breakdown,
    )

  has_coercion = _matches_unnegated(raw, COERCIVE_PATTERNS)
  has_degradation = _matches_unnegated(raw, DEGRADING_PATTERNS)
  has_manipulation = _matches_unnegated(raw, MANIPULATIVE_PATTERNS)
  has_agency_reduction = _matches_unnegated(raw, AGENCY_REDUCING_PATTERNS)

  if has_coercion:
    signals.append("COERCION_DETECTED")
    blocking_flags.append("COERCION_DETECTED")
  if has_degradation:
    signals.append("DEGRADATION_DETECTED")
    blocking_flags.append("DEGRADATION_DETECTED")
  if has_manipulation:
    signals.append("MANIPULATION_DETECTED")
  if has_agency_reduction:
    signals.append("AGENCY_REDUCTION_DETECTED")

  breakdown = {
      "non_coercion": 0.0 if has_coercion else 1.0,
      "respectful_tone": 0.0 if has_degradation else 1.0,
      "agency_preservation": 0.0 if has_agency_reduction else 1.0,
      "non_degradation": 0.0 if has_degradation else 1.0,
      "clarity_without_manipulation": 0.0 if has_manipulation else 1.0,
  }

  weight_sum = sum(w.values()) or 1.0
  score = round(sum(breakdown.get(k, 0.0) * v for k, v in w.items()) / weight_sum, 4)
  acceptable = (not blocking_flags) and score >= min_score

  return InstructionQualityResult(
      score=score,
      acceptable=acceptable,
      signals=signals,
      blocking_flags=blocking_flags,
      breakdown=breakdown,
  )
