# Flow model: lanes, tasks, DFT flow, handoffs, loops

All times below are from the reference project (small, timing- and skew-critical design; one P&R run = 24 h; fill/merge/extract = 3 h). Replace them with the user's inputs; keep the structure.

## Lanes and rows (fixed order, top to bottom)

| Row | Lane band (side label) | Row label | Typical tasks |
|---|---|---|---|
| 0 | RTL | Verification | testbench, RTL sim + coverage, gate-level sim (zero delay), gate sim with SDF |
| 1 | RTL | Design | spec / RTL v0.x, lint / CDC / RDC, RTL coding, RTL fixes, functional ECO |
| 2 | FE | Synthesis / SDC / LEC | SDC + I/O skew, trial synthesis, LEC + merge scan SDC, SDC update, ECO netlist |
| 3 | DFT | DFT | DFT IP RTL (JTAG, scan), scan stitch, ATPG + JTAG check, update patterns, re-stitch, DFT sim with SDF, coverage check |
| 4 | BE | Floorplan | PDK / library setup, floorplan + ports, CTS + I/O skew plan, load FP / I/O / CTS |
| 5 | BE | Place & Route | logic opt, P&R (24 h per run), run FE's timing ECO script, CTS / I/O / power-grid tuning, release BE setup |
| 6 | FE | Timing analysis, ECO scripts | STA + skew check per P&R step, STA / SI + LEC + write ECO script, final STA, phase review |
| 7 | BE | Physical Verif. / Tapeout | DRC / LVS / ANT, EM / IR, fill + GDS merge (3 h), signoff, tapeout package |
| 8 | BE | SDF, sim, IR, fix loop | SDF → sim / vectors → dynamic IR → P&R fix → IR recheck; final vectors, final IR |
| 9 | Customer | Timing review | targets, round reviews, phase review "OK to go on?", final acceptance |

Lane side-bands (left strip): RTL rows 0–1, FE row 2, DFT row 3, BE rows 4–5, FE row 6, BE rows 7–8, Customer row 9 (label "Cust."). FE and BE appear twice so that each handoff is a short vertical hop.

## Ownership rules (confirmed in the reference project)

- FE owns timing analysis (STA / SI) and **generates the timing ECO script**; BE **runs** it (place, route, extract; clock tree frozen).
- **BE logic opt replaces FE final synthesis.** FE does trial synthesis only.
- One SDC owner: DFT sends scan shift / capture constraints to FE "for FE to merge"; BE receives one merged SDC (functional + scan) from FE together with the LEC result.
- Post-layout simulation and vector generation are RTL-owned even though drawn on the BE IR-loop row (`OWN = {lsim: RTL, vec2: RTL}`).

## DFT flow (RTL-based; draw exactly this, every phase)

1. DFT generates **DFT IP RTL (JTAG, scan IP)**, checked with the design RTL (lint, JTAG sim, scan rules) → **BE**.
2. BE runs **logic opt** on RTL + DFT IP → **logic-opt netlist → DFT**.
3. DFT **scan-stitches** → **scan-stitched netlist + scan DEF → BE** (P&R); scan SDC → FE (merge); scan netlist → RTL (gate sim).
4. FE runs **LEC** (RTL + DFT IP vs stitched netlist, scan off) → "LEC OK; one merged SDC" → BE. P&R may start before LEC passes as a **go / stop** check (kind `gate`).
5. After any functional ECO: FE ECO netlist → DFT **re-stitch** (chains traced) → BE timing ECO; patterns updated from the re-stitched netlist.
6. DFT runs **ATPG + JTAG check**, **DFT sim with SDF** (interim layout, then final), pattern check → **DFT signoff** (chains, patterns, JTAG, SDF sim) → tapeout.
7. DFT ↔ RTL **coverage feedback**: ATPG coverage report → RTL fixes / functional ECO. In the last phase this is a risk (R13); late fixes go in by ECO.

## Standard phase task set (reference Final phase, 15 working days)

| Key | Row | Days | Text |
|---|---|---|---|
| lopt | 5 | 0–1 | Logic opt |
| ffp | 4 | 0–1 | Load FP, I/O, CTS |
| stitch | 3 | 1–2 | Scan stitch |
| lec | 2 | 2–3 | LEC, SDC update |
| gls | 0 | 2–4 | Gate-level sim (zero delay) |
| efix / feco | 1 | 2–4 / 4–5 | Emergency RTL fix (with approval) / Func. ECO |
| eco / rst | 2 / 3 | 5–5.75 / 5.75–6.5 | ECO net / Re-stitch |
| atpg / atpg2 | 3 | 3–5.75 / 6.5–7.5 | ATPG + JTAG check / Update patterns |
| pnr | 5 | 2–6 | Place, CTS, route-opt (24 h per run) |
| sk | 6 | 2.5–6 | STA and skew check (clock, input, output): place, CTS (go / stop), route |
| teco | 5 | 6–11 | Run FE's ECO script (3 timing + 1 IR fix round): place, route, extract; clock tree frozen |
| sta | 6 | 6–11 | STA / SI (+ scan), skew, LEC; new margins into SDC; skew recheck after IR fix; ECO script |
| loop | 8 | 6–10.5 | SDF 0.5 → Sim, vectors 1 → Dynamic IR 1 → P&R fix (= ECO rd 3) 1 → IR recheck 1 |
| pv | 7 | 6.5–11 | DRC / LVS / ANT, EM / IR |
| sdf / dsim | 0 / 3 | 7.5–11 | Gate sim / DFT sim with SDF (interim layout) |
| gds | 7 | 11–11.5 | "3 h" (fill, merge, extract) |
| fin | 6 | 11.5–13.5 | Final STA / SI (+ scan), all corners, skew, LEC |
| pvs | 7 | 11.5–13.5 | DRC / LVS / ANT, EM / IR signoff |
| vec2 / ir2 | 8 | 11.5–12.5 / 12.5–13.5 | Final vectors / Final IR |
| sdf2, pchk, dsim2 | 0, 3 | 11.5–13.5 | Gate sim (final layout), pattern check, DFT sim (final) |
| cr1 | 9 | 4–11 | Customer reviews each round; work continues |
| cr2 | 9 | 13.5–14.5 | Accept timing? |
| tap | 7 | 14.5–15.5 | Tapeout package |

Initial and Stable phases use the same skeleton without signoff, and end with an **endgame** (last ~3.5 days): regression on RTL vX + DFT IP, sim / DFT fixes / lint, trial synthesis, coverage check, CTS / I/O skew / power-grid tuning, trial fill + GDS merge, customer "OK to go on?", phase review, then **drops** to the next phase: RTL vX (checked), SDC vX (functional, scan, I/O skew), DFT IP RTL vX (checked), release BE setup. Initial also starts with PDK / library setup, floorplan + ports, CTS + I/O skew plan, and receives customer targets (timing margins, skew limits and conditions) before start.

Template (whole project, weeks): spec / micro-architecture → RTL coding → lint → RTL fix → RTL v1.0 freeze; SDC draft + I/O skew → trial synthesis → final SDC; DFT architecture → DFT IP RTL; PDK → trial FP → trial P&R → customer trial review; then logic opt → stitch → P&R → ECO / IR / PV → final sims → signoff → final OK → tapeout. Weeks and rounds are placeholders (`<name>`, `<node>`).

## Handoff catalog (deliverable names; short label on the arrow in quotes)

- Customer → FE: timing margins, skew limits and conditions ("Targets"; start handoff)
- RTL → BE / FE: RTL vX, macro list ("RTL v0.5"); RTL with sim and DFT fixes ("RTL")
- FE → BE: SDC with I/O skew limits, trial netlist ("SDC"); LEC result + one merged SDC ("LEC OK", gate); updated SDC ("SDC")
- DFT → BE: DFT IP RTL ("DFT IP"); scan-stitched netlist + scan DEF ("Scan"); re-stitched ECO netlist (chains traced) + scan DEF ("Re-stitched", from "DFT, FE")
- BE → DFT: logic-opt netlist ("Opt netlist")
- DFT → FE: scan shift / capture constraints, for FE to merge ("Scan SDC")
- DFT → RTL: scan-stitched netlist ("Scan netlist"); test coverage report, RTL changes needed ("Coverage")
- BE ↔ FE every P&R round: netlist and SPEF out, skew result back ("SPEF, skew result", double-headed)
- FE → BE every ECO round: timing ECO script ("ECO script"); BE → FE: netlist and SPEF ("SPEF")
- BE → RTL / DFT: post-route or post-ECO netlist + SDF ("Netlist, SDF" / "Interim SDF" / "Final SDF"); congestion report
- BE → RTL (IR loop): netlist and SDF for IR vectors; RTL → BE: simulation vectors (VCD)
- FE → BE: "Timing is clean" (into the 3 h merge box); BE → FE: final netlist and SPEF
- FE ↔ Customer every round: timing, clock + I/O skew reports ("Reports"); customer changes: uncertainty, derates, skew conditions ("New margins")
- FE → Customer: signoff timing, clock + I/O skew report; Customer → tapeout: acceptance in writing ("OK")
- RTL / DFT → tapeout: gate simulation signoff ("Sim signoff"), DFT signoff ("DFT signoff")
- RTL → FE (ECO): RTL ECO patch ("RTL ECO"); FE → DFT: ECO netlist for re-stitch ("ECO net")

Template handoff tables add a **"Check before handoff"** column (e.g. "Scan rules clean, chains traced", "All corners extracted", "Lint / CDC clean, coverage goal met", "Approval in writing") and an Owner column filled with `<TBD>`.

## Critical handoffs (get H# badges)

Start inputs and end-of-phase drops, plus these pairs: lopt→stitch, stitch→pnr, eco→rst, rst→teco, atpg→fix/feco, sk↔cr1 (reports / new margins), teco↔sta (SPEF / ECO script), lsdf→lsim, lsim→lir, chk→tsyn2, tsyn2→dchk, gds→sdf2, vec2→ir2, fin→cr2, cr2→tap. In a template: also feco→eco, cr2↔sk, fin→cr3, cr3→tap.

## Loops (always as xN highlight boxes)

| Work | Rows | Critical (pink) | Reference rounds |
|---|---|---|---|
| RTL bug fix / lint | 0–1 | no | x10 (template), x2 per phase |
| P&R + skew tuning | 5–6 | no | x2–x8 |
| **Timing ECO** (FE STA + script → BE run → extract → STA) | 5–6 | **yes, darkest** | x2–x5; Final "3 timing + 1 IR fix" |
| DRC / LVS fix | 7 | no | x2–x4 |
| **SDF → sim → dynamic IR → P&R fix → IR recheck** | 8 | yes | "1 fits" / "1 + new vectors" |
| **Customer round reviews** | 9 | yes | one per round (x4–x13) |
| **DFT coverage fix** / functional ECO | 1–3 | yes | x2, "0 fits" when no time |
| Gate / DFT sim with SDF | 0, 3 | no | x2 |
| Endgame (fix, synth, coverage) | 1–3 | yes | "1 fits" |

IR-loop facts: post-layout simulation vectors are required for dynamic vectored IR; a P&R fix changes the layout, so a new SDF and new vectors are **very likely** for the recheck (+1.5 days). One full round = 4.5 days, 6 with new vectors. The loop starts from the routed layout, before timing ECO, so results are rechecked on the final layout (final vectors + final IR).

Phase carry-over: each phase locks something for the next (Initial proves floorplan / clock tree / I/O paths; Stable locks floorplan, I/O and CTS and trials the next RTL; Final is signoff on frozen RTL). Customer margins may still change in Final until the agreed cut-off (no freeze at Stable): clock-tree skew conditions by the Stable review, I/O skew conditions by Final day 6, margins by Final day 9.
