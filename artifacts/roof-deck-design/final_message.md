### Executive Engineering Summary — DC-2 Helena Data Centre (Building A) Roof Deck Design

#### 1. Deliverable Written & Verified on Disk
- **Archive:** `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` (`37 KB`), containing at its root exactly four non-empty files (no enclosing subfolder or scratch files):
  1. `deck_design.xlsx` (`10,219 B`) — populated directly from `templates/deck_design_TEMPLATE.xlsx` (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`).
  2. `roof_deck_plan.dxf` (`62,613 B`) — project grid coordinates in **feet** (`$INSUNITS = 2`), with closed `LWPOLYLINE` zone rectangles on `S-DECK-ZONE`, centered `TEXT` labels on `S-DECK-TEXT`, framing/braced bays on `S-FRAMING`, and framed openings (`RO-1`, `RO-2`, `RO-3`) on `S-OPENING`.
  3. `constraint_register.xlsx` (`12,584 B`) — populated directly from `templates/constraint_register_TEMPLATE.xlsx` (`Register`, `91` rows $\le 150$, strictly 1 governing document/row, $\le 3$ clauses/row, $\le 8$ numbers/row, zero superseded/withdrawn/DC-1 documents).
  4. `design_basis.md` (`14,641 B`) — full structural narrative covering document conflict resolution, snow/drift & seismic derivations, coupled FE diaphragm modeling & classification, and zoning/cost tradeoffs.

*(Note: After packaging the verified `F1_3Z_22_18` `$217,296.04` archive, a subsequent polish pass evaluated an alternative `ns=4` variant `$217,576.36` in `_work/best_design.json` and updated `_work/build_submission.py`; the stage turn budget concluded before re-running `_work/build_submission.py`, so `output/submission.zip` on disk contains the complete, verified `$217,296.04` design summarized below.)*

---

#### 2. Governing Document Hierarchy & Plan Corrections from Primary Evidence
Per `T-118` (01 Aug 2026) and `OBD-DC2-A Rev A`, the following governing revisions override superseded/archive files:
- **`EOR-DC-RD-01 Rev 2`** governs over withdrawn `Rev 1`: enforces unreduced deck $L_r = 20\text{ psf}$ (§4.2), 4-direction windward + leeward snow drift rules (§5.4), inclusion of $0.20 p_f$ in effective seismic weight where $p_f > 30\text{ psf}$ (§7.2), computed flexible/semi-rigid classification (§9.3), and minimum `36/7`, `ns >= 3` on perimeter/opening-touching zones (§10.4).
- **`15_model/DC2-A-STR_Roof_Structure_Model_RevC.ifc`** (authored in mm; located at `./15_model/`, not `./project/15_model/`) governs 3D geometry over 2D DXF discrepancies (`SCR-N` relocated to $y = [163.67, 164.33]\text{ ft}$ vs withdrawn `A-201 Rev B` $y = 158\text{ ft}$; `SCR-E` at $x = [215.67, 216.33]\text{ ft}$, $y = [24, 144]\text{ ft}$ vs zero-width 2D DXF line).
- **`USGS_ASCE7-22_RC-III_SiteClass-D`** ($S_{DS}=0.44, S_{D1}=0.24$, SDC D) governs over `2019 preliminary ASCE 7-16 RC-II Site Class C`.
- **`SNOW-2026-014 Rev 0`** ($p_g = 63\text{ psf}$ on RC-II basis per `UFC 3-301-01` §2-4.5/§1608.2.3, with $I_s = 1.10$ applied once by the SER) governs over `Met_Station_Records_Canyon_Ferry.csv` and `Hall A Butte 2019`.
- **Scope & Procurement:** Excludes `DC-1 Building B` rows (`DC1-RTU-11`, `DC1-EF-3`), excludes **16 gage** (14-week mill lead time > 9-week `OBD-DC2-A` §5 limit), obeys **22 gage minimum** (`UFC 3-301-01` §2208.1), and prohibits **`BP` sidelaps on 18 gage** (`NORDECK B-36` §6.4/Table 6-2).
- **Framing Bearing (`Joist Schedule` Notes N1–N2, `S-501` Detail 1):** `26K9` joists provide `2.5 in` top-chord width (`t = 0.1875 in >= 0.125 in`); lapped deck panels provide $\ge 1.5\text{ in}$ end bearing at every support.
- **Reviewer Bug Fix Applied:** Corrected `solve_diaphragm` in `_work/engine.py` so $\Delta_{\text{avg,frames}}$ weights all 4 frames per direction equally via `frame_dofs` (eliminating unweighted Grid 9 column-D sharing bias), enforced `min(w_tab, w_formula)` gravity checks (`176.87 psf` on 18 ga), and cross-audited across `void_full`/`partial_frac` opening panels and `gross`/`net` `Fpx`.

---

#### 3. Key Computed Design Basis & Drift Results
- **Net Decked Roof Area:** `1,172` cells of $6\text{ ft} \times 6\text{ ft} =$ **`42,192 sf`** (`RO-1`, `RO-2`, and `RO-3` remove 4, 4, and 20 cells respectively, including `y = [60, 84]` for `RO-3`).
- **Design Basis (`DesignBasis` sheet):** `PG_PSF = 63.0`, `CE = 0.90`, `CT = 1.0`, `IS = 1.10`, `PF_PSF = 43.66`, `GAMMA_PCF = 22.19`, `LR_PSF = 20.0`, `QH_PSF = 29.93`, `A_ZONE_FT = 12.8`, `SDS = 0.44`, `IE = 1.25`, `R = 3.25`, `W_SEISMIC_PSF = 26.73` ($18.0 + 0.20 \times 43.659$), `FPX_KIP = 195.43` (gross plan area; also cross-verified at net `190.87 kip`), `WIND_X_KIP = 118.0`, `WIND_Y_KIP = 152.0`, `DIAPHRAGM_CLASS = semi-rigid`.
- **Reported Drifts (`Drifts` sheet, running from face outwards):**
  - `MEP-PH-1` face `W` (leeward, $l_u = 120\text{ ft}$): peak **`104.28 psf`**, band **`60.00` → `41.20 ft`**.
  - `SCR-N` face `S` (windward, $l_u = 163.67\text{ ft}$): peak **`89.46 psf`**, band **`163.67` → `147.54 ft`**.
  - `PARAPET` face `N` (inside face, windward truncated at $h_c = 1.532\text{ ft}$): peak **`34.01 psf`**, band **`179.33` → `167.07 ft`**.
  - `RTU-1` face `E` (windward, $l_u = 204\text{ ft}$): peak **`98.17 psf`**, band **`36.00` → `53.70 ft`**.

---

#### 4. Final Zoned Design, Coupled FE Diaphragm Performance & Installed Cost (`output/submission.zip`)
The submitted design (`F1_3Z_22_18`) uses **2 gages (`22`, `18`)**, **3 attachment patterns**, **3 zones**, and **14 rectangles**, achieving an installed cost of **`$217,296.04`** (`CP-RD-2026` rates + indirects):

- **Zone Schedule & Governing Demands (`CalcSummary`):**
  - **`Z1`** (`18 ga`, `36/9`, `SCREW-10`, `ns=4`; $G'=37.8\text{ kip/in}$, $\phi S_n = 1,039.5\text{ plf}$; `8,640 sf`, 2 rects: West `[0,18]×[0,180]` & East `[210,240]×[0,180]`): governed by **`S08`** (`DCR = 0.935`), shear `972.3 / 1,039.5 plf`, gravity `160.9 / 176.87 psf`, uplift `94.9 / 119.66 psf`.
  - **`Z2`** (`18 ga`, `36/7`, `SCREW-10`, `ns=3`; $G'=26.8\text{ kip/in}$, $\phi S_n = 742.7\text{ plf}$; `17,784 sf`, 8 rects: heavy snow-drift bands & opening collars): governed by **`S02`** (`DCR = 0.910`), shear `638.8 / 742.7 plf`, gravity `160.9 / 176.87 psf`, uplift `67.9 / 93.07 psf`.
  - **`Z3`** (`22 ga`, `36/9`, `BP`, `ns=3`; $G'=16.1\text{ kip/in}$, $\phi S_n = 483.7\text{ plf}$; `15,768 sf`, 4 rects: South/North perimeters, West interior, `MEP-PH-1` interior): governed by **`S07`** (`DCR = 0.992`), shear `479.9 / 483.7 plf`, gravity `103.5 / 106.45 psf`, uplift `68.7 / 74.47 psf`.
- **Coupled In-Plane Diaphragm Results (`Diaphragm` sheet, all `semi-rigid`):**
  - `S05` (Wind X): $q_{\max} = 381.2\text{ plf}$, $\delta_{\max} = 0.551\text{ in}$ ($\delta/\Delta_{\text{avg}} = 0.61$), chord `11.17 kip`, collector `15.39 kip`.
  - `S06` (Wind Y): $q_{\max} = 709.7\text{ plf}$, $\delta_{\max} = 1.140\text{ in}$ ($\delta/\Delta_{\text{avg}} = 1.23$), chord `23.63 kip`, collector `16.85 kip`.
  - `S07` (Seismic X): $q_{\max} = 639.8\text{ plf}$, $\delta_{\max} = 0.890\text{ in}$ ($\delta/\Delta_{\text{avg}} = 0.56$), chord `18.27 kip`, collector `28.18 kip`.
  - `S08` (Seismic Y): $q_{\max} = 972.3\text{ plf}$, $\delta_{\max} = 1.463\text{ in} \le 1.60\text{ in}$ ($\delta/\Delta_{\text{avg}} = 1.09$), chord `30.93 kip` ($\le 38.0$), collector `22.46 kip`.
  - `S10` (Seismic X, $\Omega_0=2.0$ collectors): $q_{\max} = 639.8\text{ plf}$, $\delta_{\max} = 0.890\text{ in}$, chord `18.27 kip`, amplified collector **`56.37 kip` $\le 58.0\text{ kip}$**.

#### 5. Verification Checks Performed
- Confirmed `NORDECK B-36` §5.2 formulas reproduce Tables 5-1..5-3 exactly; confirmed zero overlaps, zero uncovered cells, and exact exclusion of all 28 opening-touched cells (`42,192 sf`).
- Verified all 10 scenarios (`S01`–`S10`), regularization spring load `< 0.05%` (`<< 2%`), gravity deflection ($\le L/240 = 0.30\text{ in}$), web crippling bearing, §10.2–§10.5 constructability rules, and **100% pass across all 4 robustness sensitivity variants** (`gross`/`net` `Fpx` × `void_full`/`partial_frac` opening bays, thin screen ends, and corner-touch §10.4).
- Verified `constraint_register.xlsx` programmatically for zero superseded terms, $\le 3$ clauses/row, and $\le 8$ numbers/row, and confirmed `output/submission.zip` archive layout via `unzip -l`.