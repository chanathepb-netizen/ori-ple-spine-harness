# ORI Constitutional Spine (`ori-constitutional-spine`) — PLE Agent Harness

Open-source **6-pillar** physical-engineering agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (`PLE`)** following ORI's ***"A Spine, Not a Leash"*** architecture.

Vendors the standalone, zero-dependency, MIT-licensed core library [`../ori-constitutional-spine/`](../ori-constitutional-spine/) (**`ori_spine v2.0.0`**) under [`ori_spine/`](./ori_spine/) so PLE's isolated container requires zero extra installs.

## Integrated Pillars + Seer-28102026 / GTG-Omega Upgrades

1. **`ORI-DIGNITY-GATE-V2` + `EmergencyFreeze` (`INV-33`):** Zero-Safety-Tax pre-action check before `bash` / `write_file` — blocks secret exfil, `curl | sh`, grader tampering, and mock receipt fabrication while passing normal engineering commands (`python3`, `pytest`, `zip`, `rm -f /tmp/...`). Repeated hard rejections (`>= 3`) trip read-only `EmergencyFreeze`.
2. **`3-Axis Orthogonal Decision Matrix` (`INV-07/08/09`):** Decouples execution zone (`SANDBOX`/`PRIVILEGED`), schema (`VALID`/`PROHIBITED`), and trust (`VERIFIED`/`TAINTED`) with zero unprompted jargon in runtime prompts.
3. **`Machloket` Dissent Ledger:** Fresh-context, read-only adversarial critic (`up to 3 rounds`) logging `[CRITICAL]/[MAJOR]/[MINOR]` objections with SHA-256 `entry_hash` / `ledger_hash` and fail-closed `parse_verdict()`.
4. **`Teshuvah` Repair Loop:** Dignified, evidence-first root-cause repair fed by the active `MachloketLedger` summary, recording a `TeshuvahRecord` `por_hash` per round.
5. **`Shmita` Context Pruning & `5-Axis Dignity Metric` (`INV-31`):** Mindfully releases stale bulky tool outputs while protecting the constitution, contract, recent tools, Claude thinking blocks, and Gemini thought signatures; prompts pass deterministic non-coercive dignity checks (`>= 0.85`).
6. **`Discernment Core` + Hash-Chained `TrajectoryChain` (`INV-36`) + `PoR v2` Receipt:** Non-destructive injection banners on untrusted tool/MCP outputs, append-only SHA-256 `H_t = SHA256(H_{t-1} || payload_t)` trajectory verification, and canonical `por_hash` summary containing **only** counts, rule labels, and hashes (zero task content retained, compliant with PLE Fair Play). `MCPBridge` ([`mcp_bridge.py`](./mcp_bridge.py)) keeps 300+ tool MCP servers compact in memory.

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
