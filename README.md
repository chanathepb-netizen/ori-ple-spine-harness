# ORI Constitutional Spine (`ori-constitutional-spine`) — PLE Agent Harness

Open-source physical-engineering agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (`PLE`)** following the ***"A Spine, Not a Leash"*** architecture.

## 4-Stage Principled Engineering Loop

```
  Task + Files + MCP
         |
         v
  [1] Spine-Planner (read-only, 12% time share)
      -> Structured Engineering Contract: exact paths, codes, units, revision diffs
         |
         v
  [2] Spine-Solver (bash 1..600s + read/write + compact MCPBridge, 30% reserved)
      -> Code-first physics (Python/SciPy/openpyxl), primary-source reconciliation, self-audit
         |
         v
  [3] Machloket-Critic (fresh zero-sycophancy context, read-only, up to 3 rounds)
      -> Independent recomputation from raw inputs -> VERDICT: PASS | VERDICT: REVISE
         |
         +--> [4] Teshuvah-Repair (root-cause fix + re-audit) --+
         |<-----------------------------------------------------+
         |
         v
  Verified Deliverables + Executive Engineering Summary (`done`)
```

## Key Engineering Features
- **Compact `MCPBridge` ([`mcp_bridge.py`](./mcp_bridge.py)):** Wraps `taskbridge.MCPClient` in memory (zero disk writes under read-only `/opt/harness`) with lazy `initialize` + `tools/list` caching and keyword-filtered discovery so 300+ tool MCP servers (`>500 KiB`) never blow out context.
- **Anti-Sycophancy `Machloket` Covenant ([`spine_prompts.py`](./spine_prompts.py)):** Starts with a fresh conversation containing only the task, contract, and unverified summary — forbidden from issuing `VERDICT: PASS` until independent Python recomputations and file-integrity checks pass.
- **Provider-Safe Runtime ([`serve.py`](./serve.py)):**
  - Works across all 13 Google-sponsored models (`google-cloud/claude-opus-5-5` default, `gemini-4-argon`, `gemini-3.8-flash`, `gpt-oss-120b`, etc.).
  - Marks `cache_control: {"type": "ephemeral"}` on system + newest message for Claude (omitting `temperature`/`top_p` to prevent HTTP 400).
  - Preserves `message.model_dump(exclude_none=True)` verbatim so Gemini thought signatures and Claude thinking blocks stay intact.
  - Bounded concurrent tool execution (`Semaphore(6)`, under PLE's 8-request cap) with progressive tool-output compaction on context overflow.
  - Structured `[ORI-SPINE]` log telemetry and safe `WRAP_UP_SEC` / cancel handling.

## Local Offline Verification (`$0` API Cost)

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

## Validate & Run Dev Set (Requires GCP Vertex AI or Model API Key)

```bash
# 1. Static schema check via official google-research/ple kit ($0)
cd ../ple-kit
uv run python -m kit validate ../ori-ple-spine-harness

# 2. Full local check + 29 Dev Tasks (generates artifacts/ for Kaggle submission)
uv run python -m kit check ../ori-ple-spine-harness --env-file /path/to/.env
uv run python eval/run.py ../ori-ple-spine-harness --env-file /path/to/.env
```
*(No `artifacts/` directory is committed yet; run the 29 Dev Tasks and commit `artifacts/` alongside the harness before submitting to the Kaggle portal.)*

## License
Apache-2.0 (`taskbridge.py` vendored verbatim from `google-research/ple/sample_submissions/taskbridge.py`).
