"""Compatibility re-exports from vendored `ori_spine` v3.2.0."""

from ori_spine.dissent import parse_verdict
from ori_spine.repair import build_repair_prompt
from ori_spine.spine import (
    INDEPENDENT_CRITIC,
    SPINE_PLANNER,
    SPINE_SOLVER,
    build_critic_prompt,
    build_planner_prompt,
    build_solver_prompt,
)

__all__ = [
    "INDEPENDENT_CRITIC",
    "SPINE_PLANNER",
    "SPINE_SOLVER",
    "build_critic_prompt",
    "build_planner_prompt",
    "build_repair_prompt",
    "build_solver_prompt",
    "parse_verdict",
]
