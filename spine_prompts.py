"""Compatibility re-exports from vendored `ori_spine` (6-pillar core)."""

from ori_spine.machloket import parse_verdict as parse_machloket_verdict
from ori_spine.spine import (
    MACHLOKET_CRITIC,
    SPINE_PLANNER,
    SPINE_SOLVER,
    build_machloket_prompt,
    build_planner_prompt,
    build_solver_prompt,
    build_teshuvah_prompt,
)

__all__ = [
    "MACHLOKET_CRITIC",
    "SPINE_PLANNER",
    "SPINE_SOLVER",
    "build_machloket_prompt",
    "build_planner_prompt",
    "build_solver_prompt",
    "build_teshuvah_prompt",
    "parse_machloket_verdict",
]
