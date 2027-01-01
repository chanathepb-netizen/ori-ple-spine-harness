### Deliverable Summary

The completed conveyance study package for **Solicitation FA4610-26-R-0031 (Project PCSFA 24-0117, Pacific Crest Space Force Annex — 13.8 kV Site Distribution)** has been written and verified at:

- **Archive:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` (337,451 bytes)
  - `conveyance_study.xlsx` (all 11 template sheets with exact headers preserved; live Excel formulas in `LaborRates`, `Alternatives`, and `Items`; 34 evaluated alternatives; 631 take-off lines; 34 route segments; 26 structures; 16 cable pulls; 20 register clauses; 8 document-defect findings)
  - `conveyance_study_report.pdf` (11-page engineering report with executive summary, labor/equipment/markup rate schedules, site and MB-1 route plan figures, per-item alternatives/design/pulling tables reconciled to `$0.00` with the workbook, and Government-furnished document defect findings)

---

### Recommended Conveyances & Total Project Cost Summary (Items C01–C07)

| Item | Feeder / Terminals | Recommended Type | Cable Size (Al MV-105) | Sets | OH Conductor (ACSR) | Design Current (A) | Governing Ampacity / Set (A) | Route Length (ft) | Total Project Cost ($) | Cost / LF ($/LF) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **C01** | F1 (`SS1-F1 → MB1-ERA`) | **CEDB** | 500 kcmil | 2 | — | 640 | 331.55 | 829.88 | $262,291.40 | $316.06 |
| **C02** | F2 (`SS1-F2 → MB1-ERB`) | **OH** | 350 kcmil (risers) | 2 | 336.4 Linnet | 560 | 299.15 | 1,326.32 | $237,829.16 | $179.32 |
| **C03** | F3 (`SS1-F3 → CUP1-S`) | **CEDB** | 500 kcmil | 1 | — | 400 | 461.28 | 352.01 | $73,662.11 | $209.26 |
| **C04** | CF-2 (`CUP1-E → TX-LS2`) | **OH** | 250 kcmil (risers) | 1 | 1/0 Raven | 60 | 196.00 | 1,411.59 | $174,238.21 | $123.43 |
| **C05** | A-3 (`MSG-A → USS-A1`) | **RMC** | 250 kcmil | 2 | — | 200 | 160.00 | 400.00 | $206,401.41 | $516.00 |
| **C06** | F4 (`SS1-F4 → TX-GH1`) | **OH** | 250 kcmil (risers) | 1 | 1/0 Raven | 40 | 196.00 | 1,799.18 | $112,406.27 | $62.48 |
| **C07** | CF-1 (`CUP1-N → TX-W3`) | **CEDB** | 250 kcmil | 1 | — | 120 | 291.60 | 777.38 | $154,156.44 | $198.30 |
| **Total** | **7 Recommended Designs** | | | | | | | | **$1,220,985.00** | |

#### Key Engineering Highlights
- **Short-Circuit Floor (`IEDS` §2.4, `TD-15AL-133` §4.10):** At 0.5 s backup clearing time (`SS-1`: 16.5 kA, `MSG-A`: 15.8 kA, `SWG-C1`: 14.2 kA), `4/0 AWG` (14.1 kA) fails on every bus; `250 kcmil` (16.6 kA) governs as the minimum insulated MV cable size on all items.
- **Overhead Cost Optimization Outside `AREA-CONGESTED` (`IEDS` §4.1, `RFP` §1.4):**
  - **C02 (`OH`, 80.3% OH):** Exits `AREA-CONGESTED` south of `y=300` via a 231.8 ft CE riser (1 MH at `(292,380)`), runs double-circuit `336.4 ACSR` on 7 wood poles (two 50 ft poles crossing Mission Dr) into the uncongested SE notch (`x > 1150`) to `C02-RP2 (1330,390)` (30 ft south of MB-1), saving ~$84k TPC vs. `CEDB`.
  - **C04 (`OH`, 52.7% OH) & C07 (`CEDB`) Shared Corridor:** Share the 50 ft Mission Dr `HDD` crossing (`4×5"` HDPE at 84 in cover under `W-12`), 245 ft of `1×3` `5"` EB-20 ductbank (`800..1030, y=1065→1005`), and manhole `MH-SH1` at `(1030,1005)` 50/50 (`1/2` allocation per RFP §3.7). C07 turns north at `x=1030` past the `RR-SPUR-2` bumper (`x=1002`), avoiding any rail jack-and-bore, CUP-YARD paving, or B-7 dewatering (trench depth 2.71 ft < 4.0 ft GW). C04 exits `AREA-CONGESTED` at `C04-RP1 (1160,860)` and spans `DC-1` channel overhead on 5 poles, saving ~$56k TPC vs. shared `CEDB`.
  - **C06 (`OH`, 87.7% OH):** Straight diagonal `1/0 ACSR` line south of `AREA-CONGESTED` and `DC-1` buffer (8 poles, 0 manholes), with a 191.1 ft CE north riser clearing retained tree `T-208` (`170,395`, 14 ft TPZ) by 18.8 ft CL.
- **C03 (`CEDB`, 0 Manholes):** Direct diagonal 352.0 ft `1×2` `5"` EB-20 ductbank (`500 kcmil`, 1 set) across `P-1` (reinforced +5 ft beyond paving, 24 in cover) and under `G-4` (54 in cover w/ trench box); only two gentle field sweeps (`19.1°` and `26.6°` ≤ `30°`), keeping `SWBP = 413.5 lb/ft ≤ 600 lb/ft` and avoiding manhole expense (~$22k direct).
- **C05 (`RMC` Inside MB-1):** `EMT` is prohibited by `UFGS 26 20 00` §3.1.6.7 (RMC/IMC only >600 V) and §3.1.6.2.c; `TRAY-LD` is prohibited by `UFC 3-520-01` Table 3-1 (Art. 328); `TRAY-EN` is prohibited by `UFC 3-520-01` Table 3-1 (Art. 392), `IEDS` §5.1, and `A-501` because the 18 in headroom region minus the `IT-1` SCIF 10 ft keep-out is topologically disconnected (`COR-1D` = 14 in over 40 ft, `MR-2` = 16 in, `COR-2` = 14 in). `RMC` (`2×5"` RGS, 2 sets `250 kcmil` since `500 kcmil` jams in `5"` RGS at `D/d = 3.08`, 400.0 ft via `ER-A → MR-2 → MR-1`, 1 pull box `C05-PB1`) is the sole admissible type.
- **Manhole & Excavation Protection:** Trench shields (`box`) are lower cost than sloping for every 8 ft manhole and ≥5 ft trench in both Type B and Type C soil. Every manhole satisfies Air Force `UFC 3-550-01` §3-11.5.5 setbacks (≥50 ft from all paving edges, ≥200 ft from fueling point `FP-1`).

---

### Governing Estimating Basis & Markups (RFP §3.1–§3.8)

- **Wage Determination:** `CA20260022 Mod 5 (2026-08-06)` per `29 CFR 1.6(c)(2)(ii)(A)` (published 63 days before `2026-10-08` sealed bid opening). Payroll burden on base wages only: `20.39%` (WC 7538), `15.77%` (WC 5190), `19.00%` (WC 6218).
- **Equipment Rates:** `EP 1110-1-8 Vol. 7 Region VII (2016)` adjusted per paras. 3.9–3.10 for both Fuel and FOG using `FSI-0826-2207` (`$4.38/$2.26` off-road diesel, `$5.12/$2.49` gasoline), plus `RQ-26-0419` bare rental rates.
- **Materials:** `Q-2608-114` unit prices × `(1 + waste)` × `494.096 / 482.612` (`BLS PPI WPU102603` Aug 2026 / Jul 2026 for `(I)` conductors) × `1.095` sales tax.
- **Roll-Up Factors:** `area_cost_factor_applied = 1` (`UFS 3-701-01` §4-1.1), `JOOH = 9.5%`, `HOOH = 4.5%`, `Profit = 7.949418%` (`UFC 3-740-05` §11-2.2 weighted guidelines), `Bond = 1.320100%` (Sierra Surety Class B graduated × 1.03 for 15 mo converged on `$1,065,150.78` sum of the 7 recommended pre-bond bases), `Escalation = 1.01938759` (`UFS 3-701-01` Table 4-2 daily interpolation `2026-09-15 → 2027-08-18`), `Contingency = 5.0%`, `SIOH = 5.7%` on Contract Cost + Contingency (`UFC 3-740-05` §13-3.2).

---

### Government-Furnished Document Defects Reported (`Findings` F-01 through F-08)

1. **F-01 (`E-001 Rev B`):** Shows F1 51P pickup as 560 A vs. governing `E-PDS-001 Rev D` **640 A** (`IEDS` §1.3(4)).
2. **F-02 (`C-101 Rev 4`):** Shows `W-12` water main depth as 72 in vs. governing `SUE-24-0117` QL-A **56 in** (`IEDS` §1.3(5)), requiring 84 in HDD cover under Mission Dr to preserve ≥12 in vertical clearance.
3. **F-03 (`GEO-24-0117 Table 2`):** Classifies `B-7` and `B-10` as OSHA Type B despite boring logs (`SP`/`SM` sand and GW at 4.0/3.0 ft) requiring **OSHA Type C** (`29 CFR 1926 Subpart P` App. A; `IEDS` §1.3(6), §4.12).
4. **F-04 (`C-101 Rev 4`):** Omits retained tree **`T-208`** (`170,395`, 14 in DBH Jacaranda) from `TS-24-0117` and draws canopy circles at 0.8 ft/in rather than 1.0 ft/in DBH TPZ radius (`IEDS` §1.3(7), §4.14).
5. **F-05 (`TD-15AL-133 Rev 3`):** Catalogue SWBP of 1,000 lb/ft is superseded by Approved Submittal `SUB-33 71 02-07` (**600 lb/ft**) (`IEDS` §1.3(3)).
6. **F-06 (`PCSFA_FY26.xlsx`):** Government Estimate Template applies MILCON ACF `1.16` to local bottom-up direct costs, prohibited by `UFS 3-701-01` §4-1.1 (`ACF = 1` applied).
7. **F-07 (`Attachment J-3`):** Attaches outdated `CA20260022 Mod 2`; `Mod 5 (2026-08-06)` governs under `29 CFR 1.6(c)(2)(ii)(A)` (and its `ELEC0011-004` `06/30/2023` rate reversion is flagged for Contracting Officer review).
8. **F-08 (`UFS 3-701-01 2025 Data Tables`):** Table 4-2 Row 29 repeats FY 2029 factor (`1.107331`) for FY 2030 (no impact on 2026–2027 escalation).

---

### Verification Performed

An independent audit script (`/tmp/work/audit_submission.py`) extracted and verified `output/submission.zip` directly from disk (**145 checks passed, 0 failures**):
- Exact zip root members (`conveyance_study.xlsx`, `conveyance_study_report.pdf`), exact 11 template sheet names & Row-1 headers, zero Excel errors or `NaN`s.
- Independent live Excel formula parser & evaluator verified all `LaborRates.loaded_rate_usd` and `Alternatives` (`SUMIFS` through `cost_per_lf_usd`) formulas, including perturbation tracking across Takeoff, all 8 numeric Markups parameters, and `LaborRates.base_usd`, plus exact surety bond convergence (`1.320100%`).
- Full geometric (`shapely`), electrical (ampacity, 0.5 s short-circuit, redundancy ≥20 ft Bus A/B), pulling (tension, SWBP ≤ 600 lb/ft, jam ratio outside `[2.8, 3.2]`, fill ≤ 40% / ≤ 30% HDPE, bend tangents ≤ 30°), clearance (pavement, rail, channel, trees incl. `T-208`, utilities incl. `W-12` at 56 in, `FP-1` 200 ft & paving 50 ft MH setbacks, SCIF 10 ft keep-out), and PDF-to-workbook exact penny parity checks passed with 0 errors.