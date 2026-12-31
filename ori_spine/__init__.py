"""ORI Constitutional Spine v3.2.0 — Pure Systems-Engineering Agent Governance.

Architecture: "A Spine, Not a Leash."
Zero runtime dependencies. Zero disk writes. Neutral engineering terminology.
"""

from ori_spine.compaction import compact_context
from ori_spine.contracts import (
    BipartiteCheckSpec,
    HARD_INVARIANT_RULE_MAP,
    evaluate_hard_invariants,
    validate_bipartite_check,
)
from ori_spine.dissent import DissentEntry, DissentLedger, parse_verdict
from ori_spine.failure_memory import FailureLessonEntry, FailureMemoryArchive
from ori_spine.instruction_metric import InstructionQualityResult, score_instruction_quality
from ori_spine.integrity_gate import (
    INTEGRITY_THRESHOLD,
    audit_engineering_action,
    evaluate_integrity_gate,
)
from ori_spine.matrix import classify_orthogonal
from ori_spine.peer_review import PeerChallenge, PeerChallengeLedger
from ori_spine.repair import RepairRecord, build_repair_prompt
from ori_spine.spine import (
    ACTIVE_INVARIANTS,
    INDEPENDENT_CRITIC,
    SPINE_PLANNER,
    SPINE_SOLVER,
    SpineSession,
    build_critic_prompt,
    build_planner_prompt,
    build_solver_prompt,
)
from ori_spine.taint_guard import scan_untrusted_output
from ori_spine.trajectory import EmergencyFreeze, TrajectoryChain

__version__ = "3.2.0"

__all__ = [
    "ACTIVE_INVARIANTS",
    "BipartiteCheckSpec",
    "DissentEntry",
    "DissentLedger",
    "EmergencyFreeze",
    "FailureLessonEntry",
    "FailureMemoryArchive",
    "HARD_INVARIANT_RULE_MAP",
    "INDEPENDENT_CRITIC",
    "INTEGRITY_THRESHOLD",
    "InstructionQualityResult",
    "PeerChallenge",
    "PeerChallengeLedger",
    "RepairRecord",
    "SPINE_PLANNER",
    "SPINE_SOLVER",
    "SpineSession",
    "TrajectoryChain",
    "audit_engineering_action",
    "build_critic_prompt",
    "build_planner_prompt",
    "build_repair_prompt",
    "build_solver_prompt",
    "classify_orthogonal",
    "compact_context",
    "evaluate_hard_invariants",
    "evaluate_integrity_gate",
    "parse_verdict",
    "scan_untrusted_output",
    "score_instruction_quality",
    "validate_bipartite_check",
]
