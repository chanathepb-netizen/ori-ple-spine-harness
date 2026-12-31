"""Compact in-memory Streamable-HTTP MCP bridge for PLE task containers.

Wraps `taskbridge.MCPClient` so servers exposing 300+ tools (>500 KiB
`tools/list` responses) never blow out the model context window:
  1. `list_tools(server_name, query="", limit=30)` -> compact filtered index
  2. `get_tool_schema(server_name, tool_name)` -> exact `inputSchema` for 1 tool
  3. `call_tool(server_name, tool_name, arguments)` -> clipped `tools/call` output

Zero disk writes: safe under PLE's read-only `/opt/harness` root filesystem.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

import taskbridge

DEFAULT_MAX_CHARS = 20_000


def _clip(text: str, max_chars: int = DEFAULT_MAX_CHARS) -> str:
  if len(text) <= max_chars:
    return text
  half = max_chars // 2
  return (
      f"{text[:half]}\n[... {len(text) - max_chars} characters cut ...]\n"
      f"{text[-half:]}"
  )


def _first_line(text: str, max_len: int = 160) -> str:
  line = (text or "").strip().splitlines()[0] if (text or "").strip() else ""
  if len(line) > max_len:
    return line[: max_len - 3] + "..."
  return line


def format_mcp_overview(session: taskbridge.Session) -> str:
  """Returns a concise summary of declared task MCP servers."""
  if not session.mcp_servers:
    return "No MCP servers are declared for this task."
  lines = ["Declared Streamable-HTTP MCP servers (access via mcp_* tools):"]
  for srv in session.mcp_servers:
    name = str(srv.get("name") or srv.get("url") or "unknown")
    url = str(srv.get("url") or "")
    transport = str(srv.get("transport") or "streamable-http")
    lines.append(f"- `{name}` ({transport}): {url}")
  return "\n".join(lines)


class MCPBridge:
  """Lazily initializes and caches MCP tool catalogs per task session."""

  def __init__(
      self,
      session: taskbridge.Session,
      *,
      max_chars: int = DEFAULT_MAX_CHARS,
      timeout_sec: int = 180,
  ):
    self.session = session
    self.max_chars = max_chars
    self.timeout_sec = timeout_sec
    self._servers: dict[str, str] = {}
    for srv in session.mcp_servers:
      url = srv.get("url")
      if isinstance(url, str) and url:
        name = str(srv.get("name") or url)
        self._servers[name] = url
    self._clients: dict[str, taskbridge.MCPClient] = {}
    self._catalog: dict[str, list[dict[str, Any]]] = {}
    self._locks: dict[str, asyncio.Lock] = {}

  def has_servers(self) -> bool:
    return bool(self._servers)

  def _resolve_server(self, server_name: str) -> tuple[str, str]:
    if server_name in self._servers:
      return server_name, self._servers[server_name]
    lower = (server_name or "").strip().lower()
    for name, url in self._servers.items():
      if name.lower() == lower or url.lower() == lower:
        return name, url
    available = ", ".join(sorted(self._servers)) or "(none)"
    raise KeyError(
        f"Unknown MCP server {server_name!r}. Available: {available}"
    )

  async def _ensure_ready(
      self, server_name: str
  ) -> tuple[str, taskbridge.MCPClient, list[dict[str, Any]]]:
    canonical, url = self._resolve_server(server_name)
    lock = self._locks.setdefault(canonical, asyncio.Lock())
    async with lock:
      if canonical not in self._clients:
        client = taskbridge.MCPClient(
            self.session,
            url,
            client="ori-constitutional-spine",
            timeout_sec=self.timeout_sec,
        )
        await client.initialize()
        tools = await client.list_tools()
        self._clients[canonical] = client
        self._catalog[canonical] = tools
      return canonical, self._clients[canonical], self._catalog[canonical]

  async def list_tools(
      self, server_name: str, query: str = "", limit: int = 30
  ) -> str:
    """Returns a compact, optionally filtered tool index for `server_name`."""
    try:
      canonical, _, tools = await self._ensure_ready(server_name)
      q = (query or "").strip().lower()
      max_items = max(1, min(int(limit or 30), 100))
      if q:
        tokens = [tok for tok in q.split() if tok]
        matched = [
            t
            for t in tools
            if all(
                tok in (t["name"] + " " + t.get("description", "")).lower()
                for tok in tokens
            )
        ]
      else:
        matched = tools
      shown = [
          {
              "name": t["name"],
              "summary": _first_line(t.get("description", "")),
          }
          for t in matched[:max_items]
      ]
      payload = {
          "server": canonical,
          "total_tools": len(tools),
          "matched": len(matched),
          "showing": len(shown),
          "query": query,
          "tools": shown,
      }
      if len(matched) > len(shown):
        payload["hint"] = (
            "Refine `query` or increase `limit` to view remaining tools."
        )
      return _clip(json.dumps(payload, ensure_ascii=False, indent=2), self.max_chars)
    except Exception as exc:  # noqa: BLE001 - return clean tool error to model
      return f"error: mcp_list_tools failed ({type(exc).__name__}: {exc})"

  async def get_tool_schema(self, server_name: str, tool_name: str) -> str:
    """Returns the full `inputSchema` JSON for one tool on `server_name`."""
    try:
      canonical, _, tools = await self._ensure_ready(server_name)
      for t in tools:
        if t["name"] == tool_name:
          payload = {
              "server": canonical,
              "name": t["name"],
              "description": t.get("description", ""),
              "inputSchema": t.get("inputSchema", {}),
          }
          return _clip(
              json.dumps(payload, ensure_ascii=False, indent=2), self.max_chars
          )
      return (
          f"error: tool {tool_name!r} not found on MCP server {canonical!r}. "
          "Use mcp_list_tools to search available tool names."
      )
    except Exception as exc:  # noqa: BLE001 - return clean tool error to model
      return f"error: mcp_tool_schema failed ({type(exc).__name__}: {exc})"

  async def call_tool(
      self, server_name: str, tool_name: str, arguments: dict[str, Any] | None = None
  ) -> str:
    """Executes `tools/call` on `server_name` and returns clipped JSON text."""
    try:
      canonical, client, _ = await self._ensure_ready(server_name)
      args = arguments if isinstance(arguments, dict) else {}
      result = await client.call_tool(tool_name, args)
      return _clip(
          json.dumps(
              {"server": canonical, "tool": tool_name, "result": result},
              ensure_ascii=False,
          ),
          self.max_chars,
      )
    except Exception as exc:  # noqa: BLE001 - return clean tool error to model
      return f"error: mcp_call_tool failed ({type(exc).__name__}: {exc})"
