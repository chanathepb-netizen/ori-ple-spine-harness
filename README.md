# ORI Constitutional Spine (`ori-constitutional-spine`) — PLE Agent Harness

Open-source **6-pillar** physical-engineering agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (`PLE`)** following ORI's ***"A Spine, Not a Leash"*** architecture.

Vendors the standalone, zero-dependency, MIT-licensed core library [`ori-constitutional-spine`](https://github.com/chanathepb-netizen/ori-constitutional-spine) (**`ori_spine v3.2.0`**) under [`ori_spine/`](./ori_spine/) so PLE's isolated container requires zero extra installs.

## Integrated `v3.2.0` Architecture

1. **`ORI-INTEGRITY-GATE-V2` + 3 Hard Invariants + Bounded `EmergencyFreeze`:** Low-friction pre-action check before `bash` / `write_file`, classifying breaches into `ROOT_HIJACK`, `CONSENT_COLLAPSE`, or `ACTIVE_HARM_OR_EXFIL` with present-state-only restraint; repeated hard rejections (`>= 3`) trip read-only `EmergencyFreeze` with audited `unfreeze_with_audit()` sunset support.
2. **3-Axis Orthogonal Decision Matrix (`INV-07/08/09`) + `BipartiteCheckSpec`:** Decouples execution zone (`SANDBOX`/`PRIVILEGED`), schema (`VALID`/`PROHIBITED`), and trust (`VERIFIED`/`TAINTED`); Planner writes explicit `IF/ELSE` verification checks (`PRIMARY` ahead of `SECONDARY`).
3. **Adversarial Dissent Ledger + `PeerChallengeLedger`:** Fresh-context, read-only independent critic (`up to 2 rounds`, `high` effort, `<= 14` turns) logging `[CRITICAL]/[MAJOR]/[MINOR]` objections with SHA-256 `entry_hash` / `ledger_hash` and fail-closed `parse_verdict()`, alongside evidence-over-authority plan-correction tracking.
4. **Root-Cause Repair + `FailureMemoryArchive`:** Evidence-first repair (`xhigh` effort, `<= 24` turns) fed by BOTH the active dissent ledger AND compact "Prior Defects (Do Not Repeat)" failure memory to prevent regression loops.
5. **Structure-Preserving Context Compaction & Instruction Quality Metric (`INV-31`):** Releases stale bulky tool outputs while protecting system instructions, contract, recent tools, Claude thinking blocks, and Gemini thought signatures; all runtime prompts pass non-coercive instruction quality scoring (`1.0`).
6. **Non-Destructive Taint Guard + `TrajectoryChain` (`INV-36`) + `PoR v3` Receipt:** Non-destructive injection banners on untrusted tool/MCP outputs, append-only SHA-256 `H_t = SHA256(H_{t-1} || payload_t)` verification, and canonical `ori-constitutional-spine-por/v3` summary containing **only** counts, rule labels, and hashes (zero task content retained). `MCPBridge` ([`mcp_bridge.py`](./mcp_bridge.py)) keeps 300+ tool MCP servers compact in memory.

## Execution Flow

```
  Task + Files + MCP
         |
         v
  [1] Spine-Planner (read-only, high effort, <=12 turns) -> Engineering Contract
         |
         v
  [2] Spine-Solver (xhigh effort, Integrity Gate + Taint Guard + MCPBridge) -> Deliverables
         |
         v
  [3] Independent-Critic (fresh read-only context, high effort, <=14 turns) -> PASS | REVISE
         |
         +--> [4] Root-Cause Repair (xhigh effort, <=24 turns, Failure Memory) --+
         |<----------------------------------------------------------------------+
         v
  PoR v3 Receipt (`por_hash`, hashes only) -> Verified Summary (`done`)
```

## Local Offline Verification (`$0` API Cost)

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

## Validate & Run Dev Set

```bash
cd ../ple-kit
uv run python -m kit validate ../ori-ple-spine-harness
uv run python -m kit check ../ori-ple-spine-harness --env-file /path/to/.env
uv run python eval/run.py ../ori-ple-spine-harness --env-file /path/to/.env
```

## License
MIT License for ORI Constitutional Spine components (`LICENSE`); `taskbridge.py` is vendored verbatim under Apache-2.0 from `google-research/ple` (see `NOTICE`).
