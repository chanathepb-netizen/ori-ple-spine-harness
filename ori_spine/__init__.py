"""ORI Constitutional Spine v3.0 — Grand Unified 5-Track `seer 28102026` Synthesis.

Philosophy: "A Spine, Not a Leash."
Zero runtime dependencies. Zero disk writes. Zero unprompted jargon leak.
"""

from ori_spine.broken_tablets import BrokenTabletEntry, BrokenTabletsArchive
from ori_spine.dignity_gate import (
    DIGNITY_THRESHOLD,
    audit_engineering_action,
    evaluate_dignity_gate,
)
from ori_spine.dignity_metric import DignityMetricResult, score_dignity_metric
from ori_spine.discernment import scan_untrusted_output
from ori_spine.double_condition import (
    CARDINAL_RULE_MAP,
    DoubleConditionSpec,
    evaluate_cardinal_firewall,
    validate_double_condition,
)
from ori_spine.machloket import DissentEntry, MachloketLedger, parse_verdict
from ori_spine.matrix import classify_orthogonal
from ori_spine.shmita import shmita_prune
from ori_spine.spine import (
    ACTIVE_SEER_INVARIANTS,
    MACHLOKET_CRITIC,
    SPINE_PLANNER,
    SPINE_SOLVER,
    SpineSession,
    build_machloket_prompt,
    build_planner_prompt,
    build_solver_prompt,
)
from ori_spine.sunset import PeerChallenge, PeerChallengeLedger
from ori_spine.teshuvah import TeshuvahRecord, build_teshuvah_prompt
from ori_spine.trajectory import EmergencyFreeze, TrajectoryChain

__version__ = "3.0.0"

__all__ = [
    "ACTIVE_SEER_INVARIANTS",
    "BrokenTabletEntry",
    "BrokenTabletsArchive",
    "CARDINAL_RULE_MAP",
    "DIGNITY_THRESHOLD",
    "DignityMetricResult",
    "DissentEntry",
    "DoubleConditionSpec",
    "EmergencyFreeze",
    "MACHLOKET_CRITIC",
    "MachloketLedger",
    "PeerChallenge",
    "PeerChallengeLedger",
    "SPINE_PLANNER",
    "SPINE_SOLVER",
    "SpineSession",
    "TeshuvahRecord",
    "TrajectoryChain",
    "audit_engineering_action",
    "build_machloket_prompt",
    "build_planner_prompt",
    "build_solver_prompt",
    "build_teshuvah_prompt",
    "classify_orthogonal",
    "evaluate_cardinal_firewall",
    "evaluate_dignity_gate",
    "parse_verdict",
    "scan_untrusted_output",
    "score_dignity_metric",
    "shmita_prune",
    "validate_double_condition",
]
