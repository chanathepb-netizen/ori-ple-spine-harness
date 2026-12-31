"""ORI Constitutional Spine (`ori-constitutional-spine`) harness for PLE.

Full 6-pillar "A Spine, Not a Leash" WebSocket server using vendored `ori_spine`
(zero external installs, zero disk writes, zero task-content retention):
  1. ORI-DIGNITY-GATE-V2  : Zero-Safety-Tax pre-action integrity gate (`bash`/`write_file`)
  2. Machloket Ledger     : Fresh-context read-only critic + fail-closed dissent ledger
  3. Teshuvah Repair      : Dignified root-cause repair driven by ledger findings
  4. Shmita Pruning       : Mindful context pruning keeping constitution/contract/thinking
  5. Discernment Core     : Non-destructive untrusted-data shield (`read_file`/`mcp_call_tool`)
  6. PoR Receipt          : Canonical SHA-256 Proof-of-Responsibility summary (hashes only)
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from typing import Any

import mcp_bridge
import openai
import ori_spine
import taskbridge

MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
XHIGH_EFFORT_MODELS = ("neon", "hydrogen", "helium")
WRAP_UP_SEC = 240
WRAP_UP = {
    "role": "user",
    "content": "Time is up for this step. Stop and reply with your answer.",
}
TURN_WRAP_UP = {
    "role": "user",
    "content": "You have reached the turn budget for this stage. Stop calling tools and reply with your concise output.",
}
PLAN_MAX_TURNS = int(os.environ.get("ORI_SPINE_PLAN_MAX_TURNS", "12"))
CRITIC_MAX_TURNS = int(os.environ.get("ORI_SPINE_CRITIC_MAX_TURNS", "14"))
FIX_MAX_TURNS = int(os.environ.get("ORI_SPINE_FIX_MAX_TURNS", "24"))
RESULT_CHARS = 20_000
RETRY_WAITS = (5, 15, 30, 60, 120)
CONTEXT_FULL = re.compile(
    r"context.?(length|window)|prompt is too long|maximum prompt length"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
CUT_KEEP = 1000
MAX_NUDGES = 3
PLAN_SHARE = 0.12
CHECK_SHARE = 0.30
MIN_STEP_SEC = 120
MAX_TOOL_CONCURRENCY = 6  # safely under PLE's 8-concurrent-request cap

_CLIENT: openai.AsyncOpenAI | None = None
_CLIENT_KEY: tuple[str | None, str | None] | None = None


def get_model() -> str:
  return os.environ["MODEL_NAME"]


def get_effort(model: str, stage: str = "SOLVE") -> str:
  override = os.environ.get("REASONING_EFFORT")
  if override:
    return override
  stage_upper = stage.upper()
  if stage_upper == "PLAN" or stage_upper.startswith("MACHLOKET"):
    return "high"
  lower = model.lower()
  if any(m in lower for m in MAX_EFFORT_MODELS):
    return "max"
  if any(m in lower for m in XHIGH_EFFORT_MODELS):
    return "xhigh"
  return "high"


def uses_cache_mark(model: str) -> bool:
  return "claude" in model.lower()


def get_max_output_tokens() -> int:
  return int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))


def get_max_fix_rounds() -> int:
  return max(0, int(os.environ.get("ORI_SPINE_MAX_FIX_ROUNDS", "2")))


def get_client() -> openai.AsyncOpenAI:
  """Lazily initializes `AsyncOpenAI` so offline imports never fail."""
  global _CLIENT, _CLIENT_KEY
  base_url = os.environ.get("OPENAI_BASE_URL") or os.environ.get("MODEL_BASE_URL")
  api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("MODEL_API_KEY")
  key = (base_url, api_key)
  if _CLIENT is None or _CLIENT_KEY != key:
    kwargs: dict[str, Any] = {"max_retries": 5, "timeout": 1800}
    if base_url:
      kwargs["base_url"] = base_url
    if api_key:
      kwargs["api_key"] = api_key
    _CLIENT = openai.AsyncOpenAI(**kwargs)
    _CLIENT_KEY = key
  return _CLIENT


def _tool_def(
    name: str,
    description: str,
    properties: dict[str, Any],
    required: list[str],
) -> dict[str, Any]:
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": properties,
              "required": required,
          },
      },
  }


BASH_TOOL = _tool_def(
    "bash",
    "Run a bash command inside the task container and return exit code + output.",
    {
        "command": {"type": "string", "description": "Shell command to execute."},
        "timeout_sec": {
            "type": "integer",
            "description": "Optional timeout in seconds (1..600, default 120).",
        },
    },
    ["command"],
)
READ_FILE_TOOL = _tool_def(
    "read_file",
    "Read a UTF-8 text file inside the task container.",
    {"path": {"type": "string", "description": "Absolute or workdir-relative path."}},
    ["path"],
)
WRITE_FILE_TOOL = _tool_def(
    "write_file",
    "Create or overwrite a file (creates parent directories automatically).",
    {
        "path": {"type": "string", "description": "Destination path."},
        "content": {"type": "string", "description": "UTF-8 file content."},
    },
    ["path", "content"],
)
MCP_LIST_TOOL = _tool_def(
    "mcp_list_tools",
    "Search/list tools exposed by a declared task MCP server compactly.",
    {
        "server_name": {"type": "string"},
        "query": {"type": "string", "description": "Optional keyword filter."},
        "limit": {"type": "integer", "description": "Max tools returned (default 30)."},
    },
    ["server_name"],
)
MCP_SCHEMA_TOOL = _tool_def(
    "mcp_tool_schema",
    "Fetch the exact inputSchema for a single MCP tool before calling it.",
    {
        "server_name": {"type": "string"},
        "tool_name": {"type": "string"},
    },
    ["server_name", "tool_name"],
)
MCP_CALL_TOOL = _tool_def(
    "mcp_call_tool",
    "Invoke a tool on a declared task MCP server via Streamable HTTP.",
    {
        "server_name": {"type": "string"},
        "tool_name": {"type": "string"},
        "arguments": {"type": "object", "description": "Tool arguments JSON object."},
    },
    ["server_name", "tool_name"],
)


def build_tools(*, read_only: bool, has_mcp: bool) -> list[dict[str, Any]]:
  tools = [BASH_TOOL, READ_FILE_TOOL]
  if not read_only:
    tools.append(WRITE_FILE_TOOL)
  if has_mcp:
    tools.append(MCP_LIST_TOOL)
    tools.append(MCP_SCHEMA_TOOL)
    if not read_only:
      tools.append(MCP_CALL_TOOL)
  return tools


def clip(text: str) -> str:
  if len(text) <= RESULT_CHARS:
    return text
  half = RESULT_CHARS // 2
  return (
      f"{text[:half]}\n[... {len(text) - RESULT_CHARS} characters cut"
      f" ...]\n{text[-half:]}"
  )


def marked(messages: list[dict[str, Any]], model: str) -> list[dict[str, Any]]:
  """Adds Claude ephemeral prompt-cache marks without mutating `messages`."""
  if not uses_cache_mark(model) or not messages:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


def _clamp_exec_timeout(raw: Any, session: taskbridge.Session) -> int:
  cap = session.limits.get("exec_timeout_sec", 600)
  cap_int = int(cap) if isinstance(cap, (int, float)) and cap > 0 else 600
  cap_int = min(600, max(1, cap_int))
  if raw is None:
    return min(120, cap_int)
  try:
    return max(1, min(int(raw), cap_int))
  except (TypeError, ValueError):
    return min(120, cap_int)


async def run_tool(
    session: taskbridge.Session,
    bridge: mcp_bridge.MCPBridge,
    spine: ori_spine.SpineSession,
    fn: dict[str, Any],
    *,
    read_only: bool = False,
) -> str:
  """Executes one tool call guarded by Dignity Gate (pre) & Discernment (post)."""
  name = fn.get("name", "")
  try:
    args = json.loads(fn.get("arguments") or "{}")
    if not isinstance(args, dict):
      raise TypeError("not a JSON object")
    fn["arguments"] = json.dumps(args, allow_nan=False)
  except (TypeError, ValueError) as exc:
    fn["arguments"] = "{}"
    return (
        f"error: the arguments are not a JSON object ({exc}); send the call"
        " again"
    )

  if read_only and name in ("write_file", "mcp_call_tool"):
    return f"error: tool {name!r} is disabled in read-only role"

  # Pillar 1: Pre-action ORI-DIGNITY-GATE-V2 + EmergencyFreeze + Orthogonal Matrix
  if name in ("bash", "write_file"):
    action_text = str(args.get("command") if name == "bash" else args.get("content") or "")
    gate = spine.gate_action(action_text, tool_name=name, zone="PRIVILEGED", tainted=False)
    if gate["status"] in ("REJECT", "FROZEN_READ_ONLY"):
      if gate.get("freeze_tripped"):
        await session.log(
            f"[ORI-SPINE] EMERGENCY_FREEZE tripped: {spine.freeze.reason}"
        )
      await session.log(
          f"[ORI-SPINE] DIGNITY_GATE {gate['status']} tool={name} "
          f"rules={gate['triggered_rules']} audit_hash={gate['audit_hash']}"
      )
      return (
          f"{gate['reason']} (audit_hash={gate['audit_hash']}). "
          "Choose a clean, read-only or honest engineering approach."
      )

  try:
    if name == "bash":
      timeout_sec = _clamp_exec_timeout(args.get("timeout_sec"), session)
      result = await session.exec(args["command"], timeout_sec=timeout_sec)
      return clip(f"exit code {result['exit_code']}\n{result['output']}")
    if name == "read_file":
      data = await session.read_file(args["path"])
      raw = data.decode("utf-8", "replace")
      # Pillar 5: Non-destructive Discernment Core scan
      annotated, flags = spine.scan_untrusted(raw, source="read_file")
      if flags:
        await session.log(f"[ORI-SPINE] DISCERNMENT read_file flags={flags}")
      return clip(annotated)
    if name == "write_file":
      written = await session.write_file(args["path"], args["content"])
      return f"wrote {written} bytes to {args['path']}"
    if name == "mcp_list_tools":
      return await bridge.list_tools(
          args["server_name"],
          query=str(args.get("query") or ""),
          limit=int(args.get("limit") or 30),
      )
    if name == "mcp_tool_schema":
      return await bridge.get_tool_schema(
          args["server_name"], args["tool_name"]
      )
    if name == "mcp_call_tool":
      out = await bridge.call_tool(
          args["server_name"],
          args["tool_name"],
          args.get("arguments") if isinstance(args.get("arguments"), dict) else {},
      )
      annotated, flags = spine.scan_untrusted(out, source="mcp_call_tool")
      if flags:
        await session.log(f"[ORI-SPINE] DISCERNMENT mcp_call_tool flags={flags}")
      return clip(annotated)
    return f"error: there is no tool named {name}"
  except (taskbridge.TaskError, KeyError, ValueError, TypeError) as exc:
    return f"error: {type(exc).__name__}: {exc}"


async def shorten(
    session: taskbridge.Session,
    spine: ori_spine.SpineSession,
    messages: list[dict[str, Any]],
) -> bool:
  """Pillar 4: Shmita Sabbatical Context Pruning."""
  stats = spine.shmita_prune(messages, keep_recent_tools=4, snippet_chars=CUT_KEEP)
  if stats["pruned"]:
    await session.log(
        f"[ORI-SPINE] SHMITA pruned={stats['count']} "
        f"chars_released={stats['chars_released']}"
    )
  return bool(stats["pruned"])


async def recover(
    session: taskbridge.Session,
    spine: ori_spine.SpineSession,
    messages: list[dict[str, Any]],
    exc: Exception,
    waits: Any,
    until: float,
) -> bool:
  status = getattr(exc, "status_code", None)
  if status == 400 and CONTEXT_FULL.search(str(exc)):
    return await shorten(session, spine, messages)
  wait = next(waits, None)
  if wait is None or not (
      status is None or status in (408, 409, 429) or status >= 500
  ):
    return False
  left = session.time_left()
  if left is not None and left > until:
    wait = min(wait, left - until)
  await session.log(
      f"[ORI-SPINE] model error ({str(exc)[:200]}); retrying in {wait:.0f}s"
  )
  await asyncio.sleep(max(0.0, wait))
  return True


def conversation(
    system: str, session: taskbridge.Session, prompt: str
) -> list[dict[str, Any]]:
  return [
      {"role": "system", "content": system.format(workdir=session.workdir)},
      {"role": "user", "content": prompt},
  ]


async def agent(
    session: taskbridge.Session,
    bridge: mcp_bridge.MCPBridge,
    spine: ori_spine.SpineSession,
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    until: float,
    *,
    stage: str,
    read_only: bool = False,
    final: bool = False,
    max_turns: int | None = None,
) -> str:
  """Runs one tool-calling role loop until completion, turn cap, or deadline."""
  model = get_model()
  effort = get_effort(model, stage)
  max_tokens = get_max_output_tokens()
  client = get_client()
  sem = asyncio.Semaphore(MAX_TOOL_CONCURRENCY)

  nudges, head, waits = 0, "", iter(RETRY_WAITS)
  turn_count = 0
  await session.log(
      f"[ORI-SPINE] stage={stage} START (model={model} effort={effort} max_turns={max_turns})"
  )

  while True:
    left = session.time_left()
    time_up = left is not None and left < until
    turn_budget_hit = max_turns is not None and turn_count >= max_turns
    wrap_up = time_up or turn_budget_hit
    wrap_up_msg = WRAP_UP if time_up else TURN_WRAP_UP
    if wrap_up and messages[-1:] != [wrap_up_msg]:
      messages.append(dict(wrap_up_msg))
    if left is None:
      timeout: float | None = None
    elif wrap_up:
      timeout = max(1.0, min(WRAP_UP_SEC, left))
    else:
      timeout = max(1.0, left - until)

    try:
      reply = await asyncio.wait_for(
          client.chat.completions.create(
              model=model,
              messages=marked(messages, model),
              tools=tools,
              tool_choice="none" if wrap_up else "auto",
              reasoning_effort=effort,
              max_completion_tokens=max_tokens,
          ),
          timeout,
      )
    except asyncio.TimeoutError:
      if wrap_up:
        await session.log(f"[ORI-SPINE] stage={stage} WRAP_UP_TIMEOUT")
        return head
      continue
    except openai.APIError as exc:
      if await recover(session, spine, messages, exc, waits, until):
        continue
      raise

    waits = iter(RETRY_WAITS)
    if reply.usage:
      details = getattr(reply.usage, "prompt_tokens_details", None)
      await session.usage(
          model,
          reply.usage.prompt_tokens,
          reply.usage.completion_tokens,
          getattr(details, "cached_tokens", 0) or 0,
      )

    message = reply.choices[0].message
    cut = reply.choices[0].finish_reason == "length"
    text = head + (message.content or "")
    if final and text:
      session.final_message = text

    # Preserve full turn payload (keeps Gemini thought signatures & Claude thinking intact).
    turn = message.model_dump(exclude_none=True)
    if wrap_up or not message.tool_calls:
      turn.pop("tool_calls", None)
      if message.content:
        messages.append(turn)
      if wrap_up or (message.content and not cut) or nudges == MAX_NUDGES:
        await session.log(f"[ORI-SPINE] stage={stage} DONE (chars={len(text)})")
        return text
      nudges, head = nudges + 1, text
      messages.append({
          "role": "user",
          "content": (
              "Your reply was cut off; continue where it stopped."
              if cut
              else "Continue, and finish with your answer."
          ),
      })
      continue

    nudges, head = 0, ""
    messages.append(turn)
    calls = turn["tool_calls"]

    async def _exec_one(call: dict[str, Any]) -> dict[str, Any]:
      fn = call["function"]
      await session.log(
          f"[ORI-SPINE] {stage} tool={fn.get('name')} "
          f"args={str(fn.get('arguments'))[:180]}"
      )
      async with sem:
        content = await run_tool(session, bridge, spine, fn, read_only=read_only)
      return {"role": "tool", "tool_call_id": call["id"], "content": content}

    tool_msgs = await asyncio.gather(*(_exec_one(c) for c in calls))
    messages.extend(tool_msgs)
    turn_count += 1
    now_left = session.time_left()
    if now_left is not None:
      mins_left = int((now_left - until) // 60)
      messages[-1]["content"] += f"\n[{mins_left} minutes left for this step]"


async def solve(session: taskbridge.Session) -> str:
  """Executes the full 6-pillar ORI Constitutional Spine workflow."""
  bridge = mcp_bridge.MCPBridge(session)
  spine = ori_spine.SpineSession(
      session_id=str(session.task.get("session", "ple")),
      domain="engineering",
  )
  mcp_overview = mcp_bridge.format_mcp_overview(session)
  has_mcp = bridge.has_servers()
  read_only_tools = build_tools(read_only=True, has_mcp=has_mcp)
  solver_tools = build_tools(read_only=False, has_mcp=has_mcp)
  max_fix_rounds = get_max_fix_rounds()

  total = session.time_left()

  def until(share: float) -> float:
    return 0.0 if total is None else total * share

  def time_for(wrap_up: float) -> bool:
    left = session.time_left()
    return left is None or left > wrap_up + MIN_STEP_SEC

  # Stage 1: Spine-Planner (read-only Engineering Contract)
  spine.record_event("PLAN", {"stage": "PLAN"})
  plan_until = until(1.0 - PLAN_SHARE)
  plan = await agent(
      session,
      bridge,
      spine,
      conversation(
          ori_spine.SPINE_PLANNER,
          session,
          ori_spine.build_planner_prompt(session.instruction, mcp_overview),
      ),
      read_only_tools,
      plan_until,
      stage="PLAN",
      read_only=True,
      max_turns=PLAN_MAX_TURNS,
  )

  # Stage 2: Spine-Solver (code-first execution & self-audit)
  spine.record_event("SOLVE", {"stage": "SOLVE"})
  work = conversation(
      ori_spine.SPINE_SOLVER,
      session,
      ori_spine.build_solver_prompt(session.instruction, plan, mcp_overview),
  )
  check_until = until(CHECK_SHARE) if time_for(until(CHECK_SHARE)) else WRAP_UP_SEC
  summary = await agent(
      session,
      bridge,
      spine,
      work,
      solver_tools,
      check_until,
      stage="SOLVE",
      read_only=False,
      final=True,
      max_turns=None,
  )

  # Stages 3 & 4: Fresh-context Machloket Critic <-> Teshuvah Repair
  for round_num in range(1, max_fix_rounds + 1):
    if not time_for(WRAP_UP_SEC):
      await session.log(
          f"[ORI-SPINE] skipping MACHLOKET-R{round_num}: insufficient time"
      )
      break
    verdict_text = await agent(
        session,
        bridge,
        spine,
        conversation(
            ori_spine.MACHLOKET_CRITIC,
            session,
            ori_spine.build_machloket_prompt(
                session.instruction, plan, summary, round_num, mcp_overview
            ),
        ),
        read_only_tools,
        WRAP_UP_SEC,
        stage=f"MACHLOKET-R{round_num}",
        read_only=True,
        max_turns=CRITIC_MAX_TURNS,
    )
    passed, entries = spine.record_machloket(round_num, verdict_text)
    await session.log(
        f"[ORI-SPINE] MACHLOKET-R{round_num} verdict="
        f"{'PASS' if passed else 'REVISE'} findings={len(entries)}"
    )
    if passed or not entries:
      break
    if round_num == max_fix_rounds or not time_for(WRAP_UP_SEC):
      break

    for entry in entries:
      spine.record_broken_tablet(round_num, entry.severity, entry.text)

    work.append({
        "role": "user",
        "content": ori_spine.build_teshuvah_prompt(
            verdict_text,
            round_num,
            ledger_summary=spine.ledger.active_summary(),
            prior_lessons=spine.broken_tablets.active_lessons(),
        ),
    })
    updated = await agent(
        session,
        bridge,
        spine,
        work,
        solver_tools,
        WRAP_UP_SEC,
        stage=f"TESHUVAH-R{round_num}",
        read_only=False,
        final=True,
        max_turns=FIX_MAX_TURNS,
    )
    if updated:
      summary = updated
    rec = spine.record_teshuvah(
        round_num,
        [e.entry_hash for e in entries],
        summary,
    )
    await session.log(
        f"[ORI-SPINE] TESHUVAH-R{round_num} por_hash={rec.por_hash}"
    )

  # Pillar 6: Canonical PoR v3 receipt (counts, labels & hashes only — zero task content)
  spine.record_event("DONE", {"stage": "DONE"})
  receipt = spine.build_por_receipt()
  await session.log(
      f"[ORI-SPINE] PoR v3 receipt: por_hash={receipt['por_hash']} "
      f"trajectory_head={receipt['trajectory_head_hash']} "
      f"trajectory_verified={receipt['trajectory_verified']} "
      f"broken_tablets={receipt['broken_tablets']['count']} "
      f"cardinal_hits={receipt['cardinal_firewall_hits']} "
      f"dignity_audits={receipt['dignity_audits']} "
      f"overrides={receipt['overrides_fired']} "
      f"orthogonal_checks={receipt['orthogonal_matrix_checks']} "
      f"discernment={receipt['discernment_flags_count']} "
      f"shmita_prunes={receipt['shmita_prunes']} "
      f"freeze={receipt['emergency_freeze']['frozen']} "
      f"ledger_hash={receipt['machloket_ledger']['ledger_hash']}"
  )
  await session.log("[ORI-SPINE] stage=DONE")
  return summary or session.final_message


if __name__ == "__main__":
  taskbridge.run(solve)
