# ORI Constitutional Spine (`ori-constitutional-spine`) — PLE Agent Harness

Open-source **6-pillar** physical-engineering agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (`PLE`)** following ORI's ***"A Spine, Not a Leash"*** architecture.

Vendors the standalone, zero-dependency, MIT-licensed core library [`../ori-constitutional-spine/`](../ori-constitutional-spine/) (**`ori_spine v3.0.0`** — Grand Unified 5-Track `seer 28102026` synthesis) under [`ori_spine/`](./ori_spine/) so PLE's isolated container requires zero extra installs.

## Integrated `v3.0.0` Pillars

1. **`ORI-DIGNITY-GATE-V2` + 3 Cardinal Firewalls (`Track 03`) + `EmergencyFreeze` / `Yovel` Sunset:** Zero-Safety-Tax pre-action check before `bash` / `write_file`, classifying breaches into `ROOT_HIJACK`, `CONSENT_COLLAPSE`, or `ACTIVE_HARM_OR_EXFIL` with Zero-Pre-Crime restraint; repeated hard rejections (`>= 3`) trip read-only `EmergencyFreeze` with audited `unfreeze_with_audit()` sunset support.
2. **`3-Axis Orthogonal Decision Matrix` (`INV-07/08/09`) + `DoubleConditionSpec`:** Decouples execution zone (`SANDBOX`/`PRIVILEGED`), schema (`VALID`/`PROHIBITED`), and trust (`VERIFIED`/`TAINTED`); Planner writes explicit `IF/ELSE` verification checks (`PRIMARY` ahead of `SECONDARY`).
3. **`Machloket` Dissent Ledger + `PeerChallengeLedger`:** Fresh-context, read-only adversarial critic (`up to 3 rounds`) logging `[CRITICAL]/[MAJOR]/[MINOR]` objections with SHA-256 `entry_hash` / `ledger_hash` and fail-closed `parse_verdict()`, alongside respectful evidence-based plan-correction tracking.
4. **`Teshuvah` Repair + `BrokenTabletsArchive` (`Track 05`):** Dignified root-cause repair fed by BOTH the active dissent ledger AND compact "Prior Defects (Do Not Repeat)" failure memory to prevent regression loops.
5. **`Shmita` Context Pruning & `5-Axis Dignity Metric` (`INV-31`):** Mindfully releases stale bulky tool outputs while protecting the constitution, contract, recent tools, Claude thinking blocks, and Gemini thought signatures; all runtime prompts pass non-coercive dignity checks with zero jargon leak.
6. **`Discernment Core` + `TrajectoryChain` (`INV-36`) + `PoR v3` Receipt:** Non-destructive injection banners on untrusted tool/MCP outputs, append-only SHA-256 `H_t = SHA256(H_{t-1} || payload_t)` verification, and canonical `ori-constitutional-spine-por/v3` summary containing **only** counts, rule labels, and hashes (zero task content retained, compliant with PLE Fair Play). `MCPBridge` ([`mcp_bridge.py`](./mcp_bridge.py)) keeps 300+ tool MCP servers compact in memory.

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
