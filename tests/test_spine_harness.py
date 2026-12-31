"""Comprehensive $0 offline unit & end-to-end tests for ORI Constitutional Spine."""

from __future__ import annotations

import asyncio
import base64
import json
import os
import re
import socket
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import spine_prompts  # noqa: E402
import websockets  # noqa: E402


def _free_port() -> int:
  with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(("127.0.0.1", 0))
    return int(s.getsockname()[1])


def _make_chat_response(
    *,
    content: str | None = None,
    tool_calls: list[dict] | None = None,
    finish_reason: str = "stop",
    prompt_tokens: int = 120,
    completion_tokens: int = 40,
    cached_tokens: int = 20,
) -> dict:
  msg: dict = {"role": "assistant", "content": content}
  if tool_calls:
    msg["tool_calls"] = tool_calls
  return {
      "id": "chatcmpl-test",
      "object": "chat.completion",
      "created": 1798676000,
      "model": "claude-opus-5-5",
      "choices": [
          {
              "index": 0,
              "message": msg,
              "finish_reason": finish_reason,
          }
      ],
      "usage": {
          "prompt_tokens": prompt_tokens,
          "completion_tokens": completion_tokens,
          "total_tokens": prompt_tokens + completion_tokens,
          "prompt_tokens_details": {"cached_tokens": cached_tokens},
      },
  }


def _tc(call_id: str, name: str, args: dict) -> dict:
  return {
      "id": call_id,
      "type": "function",
      "function": {"name": name, "arguments": json.dumps(args)},
  }


class TestSpineUnits(unittest.TestCase):
  def test_parse_machloket_verdict(self):
    self.assertEqual(spine_prompts.parse_machloket_verdict("PASS"), (True, "PASS"))
    self.assertEqual(
        spine_prompts.parse_machloket_verdict("VERDICT: PASS"), (True, "PASS")
    )
    self.assertEqual(
        spine_prompts.parse_machloket_verdict("All checks verified.\n**VERDICT: PASS**"),
        (True, "PASS"),
    )
    passed, text = spine_prompts.parse_machloket_verdict(
        "VERDICT: REVISE\n1. [CRITICAL] kN vs lbf mismatch in memo."
    )
    self.assertFalse(passed)
    self.assertIn("[CRITICAL]", text)

    # Contradictory PASS with a CRITICAL finding must fail closed to REVISE.
    passed, _ = spine_prompts.parse_machloket_verdict(
        "1. [CRITICAL] Missing file.\nVERDICT: PASS"
    )
    self.assertFalse(passed)

    # Empty string returns (False, "") cleanly.
    self.assertEqual(spine_prompts.parse_machloket_verdict("   "), (False, ""))

  def test_submission_yaml_rules(self):
    raw = (ROOT / "submission.yaml").read_text(encoding="utf-8")
    self.assertLessEqual(len(raw.encode("utf-8")), 16384)
    m_name = re.search(r"^name:\s*(\S+)", raw, re.M)
    self.assertIsNotNone(m_name)
    assert m_name is not None
    self.assertRegex(m_name.group(1), r"^[a-z0-9][a-z0-9-]{1,38}$")
    self.assertIn("model_api: google-cloud/claude-opus-5-5", raw)
    self.assertIn("serve:", raw)
    for forbidden in ("PORT:", "OPENAI_API_KEY:", "ANTHROPIC_API_KEY:", "MODEL_API_KEY:"):
      self.assertNotIn(forbidden, raw)


class TestEndToEndSpineHarness(unittest.TestCase):
  def test_full_4_stage_loop_with_mcp_and_teshuvah(self):
    recorded_requests: list[dict] = []
    step_counter = {"n": 0}

    scripted = [
        # 1. PLAN turn 1: bash + mcp_list_tools
        _make_chat_response(
            tool_calls=[
                _tc("p1", "bash", {"command": "ls -la"}),
                _tc("p2", "mcp_list_tools", {"server_name": "apps", "query": "beam"}),
            ],
            finish_reason="tool_calls",
        ),
        # 2. PLAN turn 2: contract
        _make_chat_response(content="Contract: write /app/out/report.md in kN-m units."),
        # 3. SOLVE turn 1: bash(timeout_sec=300) + mcp_call_tool + write_file (wrong unit)
        _make_chat_response(
            tool_calls=[
                _tc("s1", "bash", {"command": "python3 -c 'print(42)'", "timeout_sec": 300}),
                _tc(
                    "s2",
                    "mcp_call_tool",
                    {
                        "server_name": "apps",
                        "tool_name": "beam_load",
                        "arguments": {"id": "B1"},
                    },
                ),
                _tc(
                    "s3",
                    "write_file",
                    {"path": "/app/out/report.md", "content": "Moment = 100 kip-ft (DRAFT)"},
                ),
            ],
            finish_reason="tool_calls",
        ),
        # 4. SOLVE turn 2: initial summary
        _make_chat_response(content="Draft wrote /app/out/report.md with Moment = 100 kip-ft."),
        # 5. MACHLOKET-R1 turn 1: independent read_file
        _make_chat_response(
            tool_calls=[_tc("m1", "read_file", {"path": "/app/out/report.md"})],
            finish_reason="tool_calls",
        ),
        # 6. MACHLOKET-R1 turn 2: REVISE finding
        _make_chat_response(
            content=(
                "VERDICT: REVISE\n"
                "1. [CRITICAL] /app/out/report.md uses kip-ft instead of required kN-m."
            )
        ),
        # 7. TESHUVAH-R1 turn 1: fix file
        _make_chat_response(
            tool_calls=[
                _tc(
                    "t1",
                    "write_file",
                    {"path": "/app/out/report.md", "content": "Moment = 135.58 kN-m (VERIFIED)"},
                )
            ],
            finish_reason="tool_calls",
        ),
        # 8. TESHUVAH-R1 turn 2: updated summary
        _make_chat_response(
            content="Fixed /app/out/report.md: converted 100 kip-ft -> 135.58 kN-m."
        ),
        # 9. MACHLOKET-R2 turn 1: re-verify
        _make_chat_response(
            tool_calls=[_tc("m2", "read_file", {"path": "/app/out/report.md"})],
            finish_reason="tool_calls",
        ),
        # 10. MACHLOKET-R2 turn 2: PASS
        _make_chat_response(content="VERDICT: PASS"),
    ]

    class MockOpenAIHandler(BaseHTTPRequestHandler):
      def log_message(self, format, *args):  # noqa: A002
        return

      def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        recorded_requests.append(body)
        idx = step_counter["n"]
        step_counter["n"] += 1
        resp = scripted[idx]
        data = json.dumps(resp).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    mock_port = _free_port()
    httpd = ThreadingHTTPServer(("127.0.0.1", mock_port), MockOpenAIHandler)
    http_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    http_thread.start()

    serve_port = _free_port()
    env = dict(os.environ)
    env.update({
        "PORT": str(serve_port),
        "MODEL_NAME": "claude-opus-5-5",
        "OPENAI_BASE_URL": f"http://127.0.0.1:{mock_port}/v1",
        "OPENAI_API_KEY": "test-dummy-key",
        "ORI_SPINE_MAX_FIX_ROUNDS": "3",
    })
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "serve.py")],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    events: dict[str, list] = {
        "logs": [],
        "usage": [],
        "exec": [],
        "write_file": [],
        "read_file": [],
        "http_methods": [],
        "done": [],
    }
    vfs: dict[str, str] = {}

    async def run_client():
      uri = f"ws://127.0.0.1:{serve_port}/"
      for _ in range(50):
        try:
          async with websockets.connect(uri, max_size=16 << 20) as ws:
            await ws.send(json.dumps({
                "type": "task",
                "protocol": 1,
                "session": "test-spine-001",
                "instruction": "Compute beam bending moment in kN-m and write /app/out/report.md",
                "workdir": "/app",
                "limits": {
                    "agent_timeout_sec": 3600,
                    "exec_timeout_sec": 600,
                    "max_output_bytes": 100000,
                    "max_write_bytes": 10000000,
                },
                "mcp_servers": [{
                    "name": "apps",
                    "url": "http://127.0.0.1:8000/mcp/",
                    "transport": "streamable-http",
                }],
            }))
            while True:
              msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=15))
              mtype = msg.get("type")
              if mtype == "log":
                events["logs"].append(msg["text"])
              elif mtype == "usage":
                events["usage"].append(msg)
              elif mtype == "exec":
                events["exec"].append(msg)
                await ws.send(json.dumps({
                    "type": "result",
                    "id": msg["id"],
                    "ok": True,
                    "exit_code": 0,
                    "output": "report_inputs.csv\n42\n",
                    "truncated": False,
                    "timed_out": False,
                }))
              elif mtype == "write_file":
                events["write_file"].append(msg)
                vfs[msg["path"]] = base64.b64decode(msg["content_b64"]).decode("utf-8")
                await ws.send(json.dumps({
                    "type": "result",
                    "id": msg["id"],
                    "ok": True,
                    "size": len(vfs[msg["path"]].encode("utf-8")),
                }))
              elif mtype == "read_file":
                events["read_file"].append(msg)
                content = vfs.get(msg["path"], "").encode("utf-8")
                await ws.send(json.dumps({
                    "type": "result",
                    "id": msg["id"],
                    "ok": True,
                    "content_b64": base64.b64encode(content).decode("ascii"),
                    "size": len(content),
                    "truncated": False,
                }))
              elif mtype == "http":
                rpc = json.loads(base64.b64decode(msg["body_b64"]).decode("utf-8"))
                method = rpc["method"]
                events["http_methods"].append(method)
                if method == "initialize":
                  payload = {"jsonrpc": "2.0", "id": rpc["id"], "result": {"protocolVersion": "2025-06-18"}}
                elif method == "notifications/initialized":
                  payload = {}
                elif method == "tools/list":
                  payload = {
                      "jsonrpc": "2.0",
                      "id": rpc["id"],
                      "result": {
                          "tools": [
                              {"name": "beam_load", "description": "Get beam load.", "inputSchema": {"type": "object"}},
                              {"name": "unrelated_tool", "description": "Other.", "inputSchema": {"type": "object"}},
                          ]
                      },
                  }
                elif method == "tools/call":
                  payload = {
                      "jsonrpc": "2.0",
                      "id": rpc["id"],
                      "result": {"content": [{"type": "text", "text": "moment=100 kip-ft"}]},
                  }
                else:
                  payload = {"jsonrpc": "2.0", "id": rpc.get("id"), "result": {}}
                body_bytes = json.dumps(payload).encode("utf-8")
                await ws.send(json.dumps({
                    "type": "result",
                    "id": msg["id"],
                    "ok": True,
                    "status": 200,
                    "headers": {"Content-Type": "application/json", "Mcp-Session-Id": "sess-1"},
                    "body_b64": base64.b64encode(body_bytes).decode("ascii"),
                    "truncated": False,
                }))
              elif mtype == "done":
                events["done"].append(msg)
                return
              elif mtype == "error":
                self.fail(f"Unexpected error frame: {msg}")
        except OSError:
          await asyncio.sleep(0.1)
      self.fail("serve.py never listened on WebSocket port")

    try:
      asyncio.run(run_client())
    finally:
      proc.terminate()
      try:
        proc.wait(timeout=5)
      except subprocess.TimeoutExpired:
        proc.kill()
      httpd.shutdown()
      httpd.server_close()

    # Verify all 10 scripted model calls ran with Claude cache_control and zero temperature/top_p
    self.assertEqual(len(recorded_requests), 10)
    for req in recorded_requests:
      self.assertNotIn("temperature", req)
      self.assertNotIn("top_p", req)
      self.assertNotIn("top_k", req)
      self.assertEqual(req.get("reasoning_effort"), "max")
      self.assertIsInstance(req["messages"][0]["content"], list)
      self.assertEqual(req["messages"][0]["content"][0]["cache_control"], {"type": "ephemeral"})

    # Verify usage, logs, MCP sequence, bash timeout_sec=300, two write_files, and final done
    self.assertEqual(len(events["usage"]), 10)
    self.assertTrue(any("stage=PLAN START" in x for x in events["logs"]))
    self.assertTrue(any("stage=SOLVE START" in x for x in events["logs"]))
    self.assertTrue(any("MACHLOKET-R1 verdict=REVISE" in x for x in events["logs"]))
    self.assertTrue(any("stage=TESHUVAH-R1 START" in x for x in events["logs"]))
    self.assertTrue(any("MACHLOKET-R2 verdict=PASS" in x for x in events["logs"]))
    self.assertEqual(
        events["http_methods"],
        ["initialize", "notifications/initialized", "tools/list", "tools/call"],
    )
    self.assertEqual(len(events["exec"]), 2)
    self.assertEqual(events["exec"][1]["timeout_sec"], 300)
    self.assertEqual(len(events["write_file"]), 2)
    self.assertEqual(vfs["/app/out/report.md"], "Moment = 135.58 kN-m (VERIFIED)")
    self.assertEqual(len(events["done"]), 1)
    self.assertIn("135.58 kN-m", events["done"][0]["final_message"])


if __name__ == "__main__":
  unittest.main()
