# ORI Constitutional Spine (`ori-constitutional-spine`) — PLE Agent Harness

Open-source **6-pillar** physical-engineering agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (`PLE`)** following ORI's ***"A Spine, Not a Leash"*** architecture.

Vendors the standalone, zero-dependency, MIT-licensed core library [`../ori-constitutional-spine/`](../ori-constitutional-spine/) under [`ori_spine/`](./ori_spine/) so PLE's isolated container requires zero extra installs.

## The 6 Integrated Pillars

1. **`ORI-DIGNITY-GATE-V2` (Pre-Action Integrity Gate):** Zero-Safety-Tax check before `bash` / `write_file` — blocks secret exfil, `curl | sh`, grader tampering, and mock receipt fabrication while passing normal engineering commands (`python3`, `pytest`, `zip`, `rm -f /tmp/...`) with zero friction.
2. **`Machloket` Dissent Ledger:** Fresh-context, read-only adversarial critic (`up to 3 rounds`) logging `[CRITICAL]/[MAJOR]/[MINOR]` objections with SHA-256 `entry_hash` / `ledger_hash` and fail-closed `parse_verdict()`.
3. **`Teshuvah` Repair Loop:** Dignified, evidence-first root-cause repair fed by the active `MachloketLedger` summary, recording a `TeshuvahRecord` `por_hash` per round.
4. **`Shmita` Context Pruning:** Mindfully releases stale bulky tool outputs on context overflow while protecting the constitution, contract, recent tools, Claude thinking blocks, and Gemini thought signatures.
5. **`Discernment Core`:** Non-destructive indirect prompt-injection tagging on `read_file` and `mcp_call_tool` (adds warning banner only; never deletes engineering data).
6. **Canonical `PoR` Receipt + Compact `MCPBridge`:** Emits a canonical SHA-256 `por_hash` receipt containing **only** counts, rule labels, and hashes (zero task content retained, compliant with PLE Fair Play). `MCPBridge` ([`mcp_bridge.py`](./mcp_bridge.py)) keeps 300+ tool MCP servers compact in memory.

## Architecture Flow

```
  Task + Files + MCP
         |
         v
  [1] Spine-Planner (read-only, 12% time share) -> Engineering Contract
         |
         v
  [2] Spine-Solver (Dignity-Gate + Discernment + MCPBridge + Shmita) -> Deliverables
         |
         v
  [3] Machloket-Critic (fresh read-only context, Ledger) -> VERDICT: PASS | REVISE
         |
         +--> [4] Teshuvah-Repair (root-cause fix + re-audit) --+
         |<-----------------------------------------------------+
         v
  PoR Receipt (`por_hash`, hashes only) -> Verified Summary (`done`)
```

## Local Offline Verification (`$0` API Cost)

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

## Validate & Run Dev Set (Requires GCP Vertex AI or Model API Key)

```bash
cd ../ple-kit
uv run python -m kit validate ../ori-ple-spine-harness
uv run python -m kit check ../ori-ple-spine-harness --env-file /path/to/.env
uv run python eval/run.py ../ori-ple-spine-harness --env-file /path/to/.env
```
*(No `artifacts/` directory is committed yet; run the 29 Dev Tasks and commit `artifacts/` before submitting to Kaggle.)*

## License
Apache-2.0 (`taskbridge.py` vendored verbatim from `google-research/ple/sample_submissions/taskbridge.py`); vendored `ori_spine/` is MIT.
