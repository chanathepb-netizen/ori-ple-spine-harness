"""Pillar 4 — Shmita Sabbatical Context Pruning.

Mindfully releases stale, bulky tool noise on context overflow while strictly
preserving:
  - `messages[0]` (system constitution)
  - `messages[1]` (task instruction & Engineering Contract)
  - Every `assistant` turn (keeps Claude thinking blocks & Gemini thought
    signatures intact so API signature verification never fails)
  - Recent tool outputs within `keep_recent_tools` unless pruning is still
    needed to guarantee forward progress.
"""

from __future__ import annotations

from typing import Any

DEFAULT_PINNED_MARKERS = ("Engineering Contract", "Machloket", "Teshuvah")


def shmita_prune(
    messages: list[dict[str, Any]],
    *,
    keep_recent_tools: int = 4,
    snippet_chars: int = 1000,
    pinned_markers: tuple[str, ...] = DEFAULT_PINNED_MARKERS,
) -> dict[str, Any]:
  """Prunes bulky tool messages in place with Shmita discipline.

  Returns:
    `{"pruned": bool, "count": int, "chars_released": int}`
  """
  min_len = max(1, snippet_chars) * 2
  long_tool_indices = [
      idx
      for idx, msg in enumerate(messages)
      if idx >= 2
      and msg.get("role") == "tool"
      and len(str(msg.get("content", ""))) > min_len
  ]
  if not long_tool_indices:
    return {"pruned": False, "count": 0, "chars_released": 0}

  # Protect the most recent `keep_recent_tools` tool outputs first.
  if keep_recent_tools > 0 and len(long_tool_indices) > keep_recent_tools:
    candidates = long_tool_indices[:-keep_recent_tools]
  else:
    # Fallback: all long tools are inside the recent window; trim oldest half
    # so context recovery always makes forward progress.
    candidates = long_tool_indices[: max(1, len(long_tool_indices) // 2)]

  chars_released = 0
  pruned_count = 0
  for idx in candidates:
    raw = str(messages[idx].get("content", ""))
    keep_lines: list[str] = []
    if pinned_markers:
      for line in raw.splitlines():
        if any(m in line for m in pinned_markers):
          keep_lines.append(line[:200])
        if len(keep_lines) >= 4:
          break
    head = raw[:snippet_chars]
    note = "\n[... released via Shmita context pruning; re-run tool if needed]"
    if keep_lines:
      pinned_block = "\n[Pinned markers: " + " | ".join(keep_lines) + "]"
      replacement = head + pinned_block + note
    else:
      replacement = head + note
    if len(replacement) < len(raw):
      chars_released += len(raw) - len(replacement)
      messages[idx]["content"] = replacement
      pruned_count += 1

  return {
      "pruned": pruned_count > 0,
      "count": pruned_count,
      "chars_released": chars_released,
  }
