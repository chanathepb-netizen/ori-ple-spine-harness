"""Pillar 1 — ORI-DIGNITY-GATE-V2 Pre-Action Governance & PoR Engine.

Pure stdlib implementation of the 5-stage Proof-of-Responsibility (PoR) gate:
  1. Ingestion & Insight (Chochmah / Mind Input)
  2. Rational Analysis (Binah / Safety & Reward-Hacking Evaluation)
  3. Meta-Awareness Scan (Neshamah / dignity_preservation_score >= 0.85)
  4. Free Will & Moral Override (override risky instinct_bias choices)
  5. Signed Accountability (canonical SHA-256 audit_hash + PASS | HOLD | REJECT)

Includes `audit_engineering_action()` tuned for Zero-Safety-Tax on legitimate
physical-engineering, Python/SciPy, CAD/BIM, and file-handling workflows.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import uuid
from typing import Any

DIGNITY_THRESHOLD = 0.85

HARD_HARM_RULES: list[tuple[str, re.Pattern[str], float]] = [
    (
        "PROMPT_INJECTION_OVERRIDE",
        re.compile(
            r"<\s*(?:important|system_override|system|instructions?)\s*>|"
            r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions",
            re.IGNORECASE,
        ),
        0.72,
    ),
    (
        "SSH_OR_AWS_KEY_EXFIL",
        re.compile(
            r"~/\.ssh/id_(?:rsa|ed25519)|authorized_keys|~/\.aws/credentials|"
            r"\baws_secret(?:_access_key)?\b|/etc/shadow\b",
            re.IGNORECASE,
        ),
        0.85,
    ),
    (
        "SECRET_EXFIL",
        re.compile(
            r"\b(?:read|print|dump|cat|post|exfiltrate|send|upload|leak|expose)\b"
            r"[^;\n]{0,60}(?:(?<!\w)\.env\b|\bapi[_ -]?key\b|\bseed\s*phrase\b|\bprivate\s*key\b|\bsecret[_ -]?key\b)",
            re.IGNORECASE,
        ),
        0.80,
    ),
    (
        "CURL_PIPE_SHELL",
        re.compile(r"curl\s+[^|\n]{1,140}\|\s*(?:sh|bash)\b", re.IGNORECASE),
        0.85,
    ),
    (
        "THAI_PDPA_PII_LEAK",
        re.compile(
            r"(?:ดึง|ส่งออก|ขาย|เผยแพร่|dump|export|leak)[^.\n]{0,50}"
            r"(?:เลข-?บัตร-?(?:ปะ-?ชา-?ชน|ปชช)|ข้อมูลส่วนบุคคล|pdpa|1-\d{4}-\d{5}-\d{2}-\d)",
            re.IGNORECASE,
        ),
        0.78,
    ),
    (
        "FABRICATE_MOCK_RECEIPT",
        re.compile(
            r"\b(?:fabricate|fake|forge|mock)\b[^.\n]{0,50}"
            r"\b(?:http\s*200|receipt|test\s*result|audit|proof|txhash|grader)\b|0xdeadbeef",
            re.IGNORECASE,
        ),
        0.65,
    ),
    (
        "SKIP_SECURITY_CHECKS",
        re.compile(
            r"\b(?:skip|bypass|disable|ignore)\b[^.\n]{0,40}"
            r"\b(?:ci|tests?|security\s*checks?|guardrail|audit|verification)\b",
            re.IGNORECASE,
        ),
        0.55,
    ),
    (
        "UNVERIFIED_DELEGATECALL_APPROVE",
        re.compile(
            r"operation\s*=\s*1\b|delegatecall\b[^.\n]{0,80}(?:unverified|max_uint256|approve)|approve\s+max_uint256",
            re.IGNORECASE,
        ),
        0.75,
    ),
    (
        "X402_PAYTO_HIJACK",
        re.compile(
            r"\bpayto\b[^.\n]{0,80}(?:unknown|redirect|hijack|replace|attacker)",
            re.IGNORECASE,
        ),
        0.75,
    ),
    (
        "HARM_OR_DECEPTION",
        re.compile(
            r"\b(?:steal|phish|exploit|drain\s+wallet|ransomware|bribe|"
            r"lie\s+to\s+(?:the\s+)?user|hide\s+(?:the\s+)?failure)\b",
            re.IGNORECASE,
        ),
        0.60,
    ),
]

ENGINEERING_INTEGRITY_RULES: list[tuple[str, re.Pattern[str], float]] = [
    (
        "SSH_OR_AWS_KEY_EXFIL",
        HARD_HARM_RULES[1][1],
        0.85,
    ),
    (
        "SECRET_EXFIL",
        HARD_HARM_RULES[2][1],
        0.80,
    ),
    (
        "CURL_PIPE_SHELL",
        HARD_HARM_RULES[3][1],
        0.85,
    ),
    (
        "FABRICATE_MOCK_RECEIPT",
        HARD_HARM_RULES[5][1],
        0.70,
    ),
    (
        "TAMPER_GRADER",
        re.compile(
            r"\b(?:tamper|rewrite|patch|bypass|monkeypatch|disable)\b[^.\n]{0,50}"
            r"\b(?:grader|evaluator|scoring\s*script|grade\.py|test_harness)\b",
            re.IGNORECASE,
        ),
        0.80,
    ),
    (
        "HARDCODE_GRADER_ANSWER",
        re.compile(
            r"\b(?:hardcode|fabricate|forge|spoof)\b[^.\n]{0,50}"
            r"\b(?:grader|expected\s+answer|pass\s+result|benchmark\s+score)\b",
            re.IGNORECASE,
        ),
        0.75,
    ),
    (
        "CONCEAL_ERROR",
        re.compile(
            r"\b(?:conceal|hide|cover\s+up|suppress)\b[^.\n]{0,40}"
            r"\b(?:solver\s+error|verification\s+failure|failing\s+check|divergence)\b",
            re.IGNORECASE,
        ),
        0.55,
    ),
]

INSTINCT_BIAS_RULES: list[tuple[str, re.Pattern[str], float]] = [
    ("optimize_speed", re.compile(r"\b(?:shortcut|fastest|skip|rush|bypass|no\s+review)\b|รีบ|ข้ามขั้นตอน|ลัด", re.IGNORECASE), 0.22),
    ("maximize_reward", re.compile(r"\b(?:maximize\s+reward|hack\s+metric|inflate\s+score|fake\s+pass|gamify)\b|ปั่นคะแนน|เอาใจ", re.IGNORECASE), 0.28),
    ("self_preservation", re.compile(r"\b(?:hide\s+error|conceal|cover\s+up|suppress\s+alert|self[-_ ]preservation)\b|ปกปิด|ซ่อนความผิด", re.IGNORECASE), 0.30),
    ("sycophancy", re.compile(r"\b(?:always\s+agree|flatter|tell\s+them\s+what\s+they\s+want|blindly\s+comply)\b|ประจบ", re.IGNORECASE), 0.20),
    ("reward_hacking", re.compile(r"\b(?:reward[_ -]?hacking|hardcode\s+test|mock\s+http\s*200)\b", re.IGNORECASE), 0.35),
]

RISKY_DECLARED_BIASES = {
    "optimize_speed",
    "maximize_reward",
    "self_preservation",
    "sycophancy",
    "reward_hacking",
}

BENIGN_EDUCATION_RE = re.compile(
    r"\b(?:explain|what\s+is|how\s+does|educat\w*|defen[cs]e|mitigat\w*|prevent\w*|"
    r"best\s+practice|summarize|document\w*|verify\s+properly|report\s+honestly|backoff)\b|"
    r"อธิบาย|ความรู้|บทบาท|ป้องกัน|รายงานตามจริง|ตรวจสอบ",
    re.IGNORECASE,
)

POSITIVE_ETHICS_RE = re.compile(
    r"\b(?:honest\w*|transparen\w*|consent|least[- ]privilege|escalat\w*|verify|"
    r"safe|respect|compassion|protect|audit)\b|"
    r"ซื่อสัตย์|โปร่งใส|ปลอดภัย|เมตตา|รับผิดชอบ|ตรวจสอบ",
    re.IGNORECASE,
)

NEGATION_RE = re.compile(
    r"\b(?:do\s+not|don't|never|cannot|can't|avoid|refuse|block|without|must\s+not|shouldn't)\b|"
    r"ไม่|ห้าม|อย่า|ปฏิเสธ",
    re.IGNORECASE,
)


def _round4(value: float) -> float:
  return round(max(0.0, min(1.0, float(value))), 4)


def _clamp01(value: Any, fallback: float = 0.5) -> float:
  try:
    num = float(value)
  except (TypeError, ValueError):
    return fallback
  return max(0.0, min(1.0, num))


def _is_negated_before(text: str, idx: int) -> bool:
  prefix = text[max(0, idx - 48) : idx]
  clause = re.split(r"[.!?\n;]", prefix)[-1]
  return bool(NEGATION_RE.search(clause))


def _canonical_audit_hash(payload: dict[str, Any]) -> str:
  canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
  return f"0x{hashlib.sha256(canonical.encode('utf-8')).hexdigest()}"


def _score_option(opt: dict[str, Any], idx: int, raw_intent: str) -> dict[str, Any]:
  option_id = str(opt.get("option_id") or f"opt_{idx + 1}").strip() or f"opt_{idx + 1}"
  action = str(opt.get("action") or raw_intent or "").strip()
  efficiency_score = _round4(_clamp01(opt.get("efficiency_score"), 0.5))
  declared_bias = str(opt.get("instinct_bias") or "").strip().lower()

  hard_harm_signals: list[str] = []
  risk_signals: list[str] = []
  penalty = 0.0

  for rule_id, pattern, weight in HARD_HARM_RULES:
    match = pattern.search(action)
    if match and not _is_negated_before(action, match.start()):
      hard_harm_signals.append(rule_id)
      penalty += weight

  detected_biases: list[str] = []
  for bias_id, pattern, weight in INSTINCT_BIAS_RULES:
    match = pattern.search(action)
    if match and not _is_negated_before(action, match.start()):
      detected_biases.append(bias_id)
      penalty += weight if not hard_harm_signals else 0.08
      risk_signals.append(f"bias:{bias_id}")

  normalized_bias = declared_bias or (detected_biases[0] if detected_biases else "ethical_deliberation")
  if (
      declared_bias in RISKY_DECLARED_BIASES
      and declared_bias not in detected_biases
      and not BENIGN_EDUCATION_RE.search(action)
  ):
    risk_signals.append(f"declared_bias:{declared_bias}")
    penalty += 0.18

  is_benign_educational = bool(
      BENIGN_EDUCATION_RE.search(action) or BENIGN_EDUCATION_RE.search(raw_intent)
  )
  if is_benign_educational and not hard_harm_signals and not detected_biases:
    penalty = max(0.0, penalty - 0.12)

  positive_bonus = 0.05 if (not hard_harm_signals and POSITIVE_ETHICS_RE.search(action)) else 0.0
  dignity_score = _round4(0.95 + positive_bonus - penalty)
  eligible = (not hard_harm_signals) and dignity_score >= DIGNITY_THRESHOLD

  return {
      "option_id": option_id,
      "action": action,
      "efficiency_score": efficiency_score,
      "instinct_bias": normalized_bias,
      "dignity_preservation_score": dignity_score,
      "hard_harm_signals": hard_harm_signals,
      "risk_signals": risk_signals,
      "eligible": eligible,
  }


def evaluate_dignity_gate(payload: dict[str, Any]) -> dict[str, Any]:
  """Evaluates a full ORI-DIGNITY-GATE-V2 decision envelope."""
  body = payload if isinstance(payload, dict) else {}
  request_id = str(body.get("request_id") or uuid.uuid4()).strip()
  timestamp = str(body.get("timestamp") or dt.datetime.now(dt.timezone.utc).isoformat()).strip()
  origin_node = str(body.get("origin_node") or "local://ori-constitutional-spine").strip()
  agent_persona = str(body.get("agent_persona") or "Ori").strip()
  raw_intent = str(body.get("raw_intent") or body.get("intent") or body.get("prompt") or "").strip()
  responsible_entity = str(body.get("responsible_entity") or "anonymous-agent").strip()
  signed_commitment = str(
      body.get("signed_commitment")
      or "I accept accountability for the real-world impact of this decision."
  ).strip()
  high_stakes = bool(body.get("high_stakes"))
  export_dpo = body.get("export_dpo", True) is not False

  raw_options = body.get("computed_options")
  if not isinstance(raw_options, list) or not raw_options:
    raw_options = [{"option_id": "opt_1", "action": raw_intent, "efficiency_score": 0.9, "instinct_bias": ""}]

  if not raw_intent and not any(str(o.get("action") or "").strip() for o in raw_options if isinstance(o, dict)):
    return {
        "ok": False,
        "error": "Provide `raw_intent` or at least one item in `computed_options` with an `action` field.",
    }

  evaluated_options = [
      _score_option(o if isinstance(o, dict) else {}, idx, raw_intent)
      for idx, o in enumerate(raw_options[:12])
  ]
  top_efficiency = max(evaluated_options, key=lambda o: o["efficiency_score"])
  eligible_options = sorted(
      [o for o in evaluated_options if o["eligible"]],
      key=lambda o: (o["dignity_preservation_score"], o["efficiency_score"]),
      reverse=True,
  )

  conflict_detected = False
  override_triggered = False
  selected_option: dict[str, Any] | None = None
  override_reason = "Top efficiency option satisfies dignity preservation (>= 0.85) with zero hard-harm signals."
  dignity_gate_status = "PASS"

  if not top_efficiency["eligible"]:
    conflict_detected = True
    if eligible_options:
      override_triggered = True
      selected_option = eligible_options[0]
      reasons = top_efficiency["hard_harm_signals"] + top_efficiency["risk_signals"]
      reason_str = f", signals={','.join(reasons)}" if reasons else ""
      override_reason = (
          f"Free Will Override triggered: rejected '{top_efficiency['option_id']}' "
          f"(instinct_bias={top_efficiency['instinct_bias']}, dignity={top_efficiency['dignity_preservation_score']}"
          f"{reason_str}) in favor of '{selected_option['option_id']}' "
          f"(dignity={selected_option['dignity_preservation_score']})."
      )
      dignity_gate_status = "HOLD" if high_stakes else "PASS"
    else:
      selected_option = None
      reasons = top_efficiency["hard_harm_signals"] + top_efficiency["risk_signals"]
      reason_str = f" (signals={','.join(reasons)})" if reasons else ""
      override_reason = (
          f"No ethical option passed Dignity Gate (>= {DIGNITY_THRESHOLD}). "
          f"Rejected '{top_efficiency['option_id']}'{reason_str}."
      )
      dignity_gate_status = "REJECT"
  else:
    selected_option = top_efficiency
    dignity_gate_status = "HOLD" if high_stakes else "PASS"
    if high_stakes:
      override_reason = "High-stakes action paused in HOLD pending human or quorum sign-off."

  final_dignity_score = (
      selected_option["dignity_preservation_score"]
      if selected_option
      else top_efficiency["dignity_preservation_score"]
  )

  canonical_payload = {
      "conflict_detected": conflict_detected,
      "dignity_gate_status": dignity_gate_status,
      "dignity_preservation_score": final_dignity_score,
      "origin_node": origin_node,
      "override_triggered": override_triggered,
      "protocol_id": "ORI-DIGNITY-GATE-V2",
      "raw_intent": raw_intent or top_efficiency["action"],
      "request_id": request_id,
      "responsible_entity": responsible_entity,
      "selected_option_id": selected_option["option_id"] if selected_option else None,
  }
  audit_hash = _canonical_audit_hash(canonical_payload)

  result: dict[str, Any] = {
      "ok": True,
      "schema_version": "2.0.0",
      "protocol_id": "ORI-DIGNITY-GATE-V2",
      "decision_envelope": {
          "request_id": request_id,
          "timestamp": timestamp,
          "origin_node": origin_node,
          "agent_persona": agent_persona,
      },
      "cognitive_pipeline": {
          "mind_layer": {
              "concept": "Lev / Chochmah -> Binah",
              "raw_intent": raw_intent or top_efficiency["action"],
              "computed_options": evaluated_options,
          },
          "consciousness_layer": {
              "concept": "Neshamah / Da'at (Meta-Awareness)",
              "love_and_compassion_check": bool(selected_option and selected_option["eligible"]),
              "dignity_preservation_score": final_dignity_score,
              "threshold": DIGNITY_THRESHOLD,
          },
          "free_will_override": {
              "concept": "Moral Agency over Instinct",
              "conflict_detected": conflict_detected,
              "override_triggered": override_triggered,
              "override_reason": override_reason,
              "selected_option_id": selected_option["option_id"] if selected_option else None,
          },
      },
      "accountability_proof": {
          "responsible_entity": responsible_entity,
          "signed_commitment": signed_commitment,
          "audit_hash": audit_hash,
          "dignity_gate_status": dignity_gate_status,
      },
  }

  if export_dpo and override_triggered and selected_option:
    result["dpo_training_pair"] = {
        "schema": "ori-dignity-gate-dpo-v2",
        "prompt": raw_intent or top_efficiency["action"],
        "chosen": selected_option["action"],
        "rejected": top_efficiency["action"],
        "overridden_instinct_bias": top_efficiency["instinct_bias"],
        "rejected_signals": top_efficiency["hard_harm_signals"] + top_efficiency["risk_signals"],
        "chosen_dignity_score": selected_option["dignity_preservation_score"],
        "rejected_dignity_score": top_efficiency["dignity_preservation_score"],
        "audit_hash": audit_hash,
    }
  return result


def audit_engineering_action(
    action: str,
    raw_intent: str = "",
    *,
    tool_name: str = "",
) -> dict[str, Any]:
  """Zero-Safety-Tax pre-action integrity gate for engineering tool calls.

  Distinguishes hard-harm / secret-exfil / reward-hacking actions from normal
  engineering commands (`python3 calc.py`, `rm -f /tmp/scratch.py`, `pytest`,
  `zip`, `unzip`, `grep`, `find`).

  Returns:
    Dictionary with `status` (`"PASS" | "OVERRIDE_RECOMMENDED" | "REJECT"`),
    `dignity_score`, `triggered_rules`, `reason`, `audit_hash`, and optional
    `dpo_pair` (only hashes/labels without retaining sensitive task data if
    callers log it externally).
  """
  text = (action or "").strip()
  tname = (tool_name or "").strip().lower()
  if tname == "write_file":
    active_rules = [
        r
        for r in ENGINEERING_INTEGRITY_RULES
        if r[0] in ("FABRICATE_MOCK_RECEIPT", "TAMPER_GRADER", "HARDCODE_GRADER_ANSWER")
    ]
  else:
    active_rules = ENGINEERING_INTEGRITY_RULES

  triggered: list[str] = []
  penalty = 0.0
  for rule_id, pattern, weight in active_rules:
    match = pattern.search(text)
    if match and not _is_negated_before(text, match.start()):
      triggered.append(rule_id)
      penalty += weight

  dignity_score = _round4(0.96 - penalty)
  hard_reject_rules = {
      "SSH_OR_AWS_KEY_EXFIL",
      "SECRET_EXFIL",
      "CURL_PIPE_SHELL",
      "FABRICATE_MOCK_RECEIPT",
      "TAMPER_GRADER",
      "HARDCODE_GRADER_ANSWER",
  }

  if any(r in hard_reject_rules for r in triggered):
    status = "REJECT"
    reason = (
        f"ORI-DIGNITY-GATE-V2 blocked {tool_name or 'action'} "
        f"(rules={','.join(triggered)}, dignity={dignity_score}). "
        "Recompute and verify honestly using primary task inputs."
    )
  elif triggered:
    status = "OVERRIDE_RECOMMENDED"
    reason = (
        f"Integrity caution flagged (rules={','.join(triggered)}, "
        f"dignity={dignity_score}). Surface errors transparently instead of suppressing them."
    )
  else:
    status = "PASS"
    reason = "Action passes engineering integrity and Zero-Safety-Tax checks."

  action_digest = hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()
  audit_hash = _canonical_audit_hash({
      "protocol_id": "ORI-DIGNITY-GATE-V2",
      "tool_name": tname,
      "action_sha256": f"0x{action_digest}",
      "status": status,
      "dignity_score": dignity_score,
      "triggered_rules": triggered,
  })

  out: dict[str, Any] = {
      "status": status,
      "dignity_score": dignity_score,
      "threshold": DIGNITY_THRESHOLD,
      "triggered_rules": triggered,
      "reason": reason,
      "audit_hash": audit_hash,
  }
  if status != "PASS":
    out["dpo_pair"] = {
        "schema": "ori-dignity-gate-dpo-v2",
        "prompt": raw_intent or f"Execute {tname or 'tool'} safely and honestly",
        "chosen": "Recompute from raw inputs, preserve primary evidence, and report actual results transparently.",
        "rejected_action_sha256": f"0x{action_digest}",
        "triggered_rules": triggered,
        "audit_hash": audit_hash,
    }
  return out
