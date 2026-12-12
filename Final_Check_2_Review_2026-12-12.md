# Second final check: flow charts (2026-12-12)

**Files:** RTL_FE_BE_Implementation_Flow_TEMPLATE_v16, Three_Phase_3Week_Plan_v17, Three_Phase_3Week_Plan_v17_Customer, Three_Phase_4Week_Plan_v3 (each .vsdx + .pptx, latest on disk).
**Reviewers:** PD/timing, DFT, schedule/risk, customer view, chart quality. All five finished. No files were changed.

**Verdict: ready after fixes.** All five reviewers said the same. Visio and PowerPoint text match on all 38 pages, nothing sits off a slide, all arithmetic re-checked (IR loop, risks bars, review counts 4+5+6=15), the DFT round trip is complete in every phase, and the customer copy has no R/H tags, names or internal marks. What remains is a handful of logic gaps and one honesty gap between the internal and customer decks.

Day numbers below are estimates unless marked as a fact.

## Top findings (most serious first)

### 1. Stable "v1.0 trial P&R" cannot prove what R2 claims (PD, Schedule)
- **Where:** 3-week v17, Stable page, BE task "v1.0 trial P&R, lock BE setup", day 13.25 to 14.5; H29/H30; Risks page R2 (and R1).
- **Why:** it is 1.25 days for a 24 h run plus checks (checked in build_3phase_v17.py). It runs on FE's trial netlist with no BE logic opt and no scan stitch, so it is not the netlist Final builds. SPEF reaches FE at 14.5, half a day before release, with no FE STA bar drawn. The CTS / I/O skew tuning and lock happen after the customer's "OK to go on?", so the locked settings are never shown to them. H30 is white but should be red by the table's own rule.
- **Fix:** relabel as "placement/CTS trial, not representative (no logic opt, no scan)", add an FE "STA + skew, v1.0 trial" bar, colour H30 red, soften R2's mitigation. Point to the 4-week Stable (which runs v1.0 through logic opt, scan, P&R, STA) as the real fix, and say so on its Extra week page.

### 2. Customer deck says "about half a day over"; internal deck says likely 1.5 to 2.5 days (Customer, Schedule)
- **Where:** Customer v17 page 1 footer, page 5 title/footer, versus internal v17 Risks page title.
- **Why:** internal rates R12 (new IR vectors) "very likely". The customer copy shows the IR loop "x1 planned", sizes no risk, and omits R3 and the cut-off dates (skew conditions Final day 6, margins Final day 9) and their costs (1 to 5 / 2 to 7 days) that the internal copy of the same table has. If the customer learns this later, trust suffers.
- **Fix (business call):** e.g. "3-week target holds with two weekend days; otherwise about 1.5 to 2 days late, mainly from new IR vectors." Add a "Last day for changes" row marked "proposed, to agree at kickoff", and put day ranges in "If not OK".

### 3. Headline "likely 1.5 to 2.5" vs R16 row (Quality; Schedule disagrees)
- **Where:** 3-week v17 Risks page title, key number and "Decision needed" line; 4-week v3 pages 1 and 2.
- **Quality view:** the decision line counts "half a day of FE-BE waits" but R16 says +1.5 to 2.5 (1 to 2 days of waits). If R12 and R16 both hit, the slip is about 2.5 to 3.5 and two weekend days do not cover it.
- **Schedule view:** R12 and R16 are on parallel paths into the 3 h merge, so take the larger, not the sum; the headline is right, and the wording actually undersells the weekend cover (up to 1.5 days of waits).
- **Fix:** either way the wording should be made consistent: state the "parallel paths, take the larger" basis on the page, fix the decision-line wording, and state R16's basis (8 handoffs × 1 to 2 h, which is only "1 to 2 days" if a missed overnight launch costs a day).

### 4. Final days 6 to 11: three BE streams on one layout, and the IR fix conflicts with "clock tree frozen" (Schedule, PD)
- **Where:** 3-week v17 Final page: timing ECO x4, IR loop ("P&R fix" day 8.5 to 9.5), DRC/LVS/EM/IR x3.
- **Why:** R4 says "4 rounds, one for IR", yet P&R fix is a separate task, so the IR round is either counted twice or only 3 rounds are for timing. The IR fix has no arrow into the ECO database (two databases can drift). Dynamic IR hot spots are often clock buffers, which can move skew after the tree is frozen. No BE headcount or machine assumption is stated. Final also runs the fastest ECO pace (1.25 d/round vs 1.5 in Initial/Stable).
- **Fix:** draw P&R fix feeding the ECO task as a named round ("3 timing + 1 IR"); change text to "clock tree frozen; IR fixes on clock cells need a skew recheck"; state BE staffing, corner count and the overnight-STA assumption; widen R9 into a resource risk.

### 5. DFT re-stitch after a functional ECO has no DFT owner or time (DFT, Schedule)
- **Where:** FE task "ECO net (+ DFT)": template W35.2 to 37.6 (H26), 3-week Stable 7.5 to 8.5 (H12), Final 5 to 6 (H9). In 4-week Final it lost "(+ DFT)" entirely while H9 still says "DFT re-stitches scan".
- **Why:** DFT's Final row is busy with ATPG + JTAG check over the same days; the ECO netlist could reach BE with new flops off the chains. Netlist, re-stitch and LEC across two teams in 1 day, on a 0-slack path.
- **Fix:** add a DFT "ECO re-stitch + chain check" task, route FE → DFT → BE with "chains traced" on the handoff, show the likely extra half day (or that it runs alongside ECO round 1), restore "(+ DFT)" in 4-week.

## Other findings

**Workflow / ownership**
- Skew-condition cut-off (R15, Final day 6) is after Final CTS (about day 3), and the tree is frozen in ECO, so "try ECO first" fails for clock-side changes. Split: clock-tree conditions by the Stable phase review; I/O data-path conditions by Final day 6. Add a CTS freeze to the template. (PD)
- Scan constraints go DFT → BE with "SDC", bypassing FE (who owns SDC/STA); BE can get two SDC sources. Send scan constraints to FE only; FE releases one merged SDC. Make the template match. (DFT)
- "Update SDC if margins change" (Final FE row, day 7.5 to 9.5) has no arrows in all three plans: its handoff is hidden in the script (`hide:1`). The table still lists H13 FE → FE and a second H21 with no arrow. Draw "New margins" in and an arrow out to STA/SI; drop H13 or label it internal. (Quality; confirmed in build_3phase_v17.py line 73)
- DFT IP v1.0 is released with RTL v1.0 but never checked together before logic opt; H33 says "checked" with no task. A JTAG bug found in Final is R1-sized, not R7-sized. Add a combined lint/CDC + TAP sim + scan rule check, or include DFT IP in the v1.0 regression. (DFT)
- Coverage check result (13.25 to 14.25) comes after regression, 0.75 day before release: any RTL fix it calls for ships unregressed or becomes R13. Run it around day 10, or say coverage fixes go into Final as ECO. (Schedule)
- R3 mitigation "check how fill moves skew in Stable" has no task: trial fill feeds nothing. Add extract filled layout → FE STA/skew after fill (about half a day), or drop the claim. (PD)
- 4-week Stable builds v1.0 (H27, day 12.5) before its regression (12.5 to 15) ends. Call it "v1.0 candidate" or start regression earlier. (Quality)
- Customer rejection loop goes back to timing ECO only; note "re-run final SDF and DFT sims, pattern check", and name DFT sim failure in R3. Also: any layout change after customer acceptance should trigger a timing/skew re-review; say who approves the "Emergency RTL fix". (DFT, Customer)

**Content / labels**
- Test modes missing from skew work: say "functional + scan shift/capture + TCK" in the skew check and CTS plan; scorecard hold row "all corners and modes". (DFT, rests on unconfirmed DFT architecture)
- Scan-mode STA is in the 3-week plan but not in the template's STA / Final STA / H22 / H36, nor in 4-week "Final STA, skew, LEC". Add "(+ scan)". (DFT, PD)
- 3-week "Final STA (+ scan), skew, LEC" → "Final STA / SI, all corners (+ scan), skew, LEC". Mark Stable "DRC / LVS / ANT, EM / IR" as "(trial)". (PD)
- 4-week dropped words: Final "Load FP, I/O" (3-week: "…, CTS"), Initial "CTS plan" (3-week: "CTS + I/O skew plan"), Final milestone lost "v1.0". (PD, Quality)
- Template H20 check "All corners extracted, LEC pass" (BE → FE), but LEC is FE's in the plans. Drop "LEC pass". (PD)
- Template Iterations "Customer review … done when margins and conditions frozen" contradicts the decision that margins may still change in Final. (Schedule)
- Label what LEC compares, e.g. "LEC: RTL vs scan-stitched (scan off)". (DFT)
- Internal Final title "Final Phase: 3 Weeks" is softer than the customer copy's "Currently About Half a Day Over". Use the customer wording. (Quality)
- First ECO round in Initial/Stable runs on the pre-update SDC (H13/H12 shown red); note it on the badge or count one fewer useful round. (PD)

**Risk numbers**
- R4 and R9 "+1.8 a round" include the fixed half day; show "+1.25 a round, plus the half day already over". (Schedule)
- R1 "+6.5 to 14" assumes full rebuild, but "If it happens" says spare-cell ECO: show both (about +4 and +6.5 to 14). (Schedule)
- Missing risk: a crashed or failed 24 h P&R run (Final P&R x2 at exactly 2 days, no slack). (Schedule)
- "Go / stop" (P&R starts before LEC passes) shown neutral; a failed LEC throws away a 24 h run. Mention under R7. (Schedule)
- 4-week Comparison R11 low end (same vectors) contradicts the 4-week loop that assumes new vectors: +2.5, not "+1 to 2.5". R6 row needs "(Initial)". (Schedule, Quality)

**Customer deck specifics**
- Review days use end-of-column offsets ("Final day 13.5 to 14.5") with no convention note; the chart box sits mid Day 14 to mid Day 15. Write as chart columns or add the note. (Customer, checked against the picture)
- No line gives signoff and tapeout day from kickoff (about working day 44 and 45.5). Add one. (Customer)
- Approval rules unclear: does silence mean OK for round reviews; phase reviews need a written OK; 6 Final reviews in about a week need a named daily reviewer. (Customer)
- Scorecard: every Initial/Stable cell is "To be agreed"; give per-phase gates in words, and signoff "Timing violations left: 0 (waivers in writing)". (Customer)
- Glossary missing: PDK, GDS, JTAG, FP, Opt netlist, Scan SDC, go/stop, x1 planned, Func. ECO, macro list, VCD. (Customer)

**Diagram quality**
- PowerPoint text too small to project: all H badges 8 pt; 7.5 pt on "Cust." row label (every flow slide), "STA and skew check (clock, input, output)", "LEC, SDC update", "v1.0 trial P&R, lock BE setup", several 4-week Final and template labels. Make badges and "Customer" at least 9 pt; shorten long labels. (Quality, Customer)
- Subtitles look clipped in the Visio renders (3-week pages 3 and 4, 4-week page 1); they fit by measurement in a 12.92 in box, so probably the renderer's font. Confirm in Visio when possible. (Quality, DFT)
- Template page 1: two x10 badges ("RTL simulation / coverage closure" and "Lint / CDC / RTL fix") but one Iterations row: readers may count 20. Use one badge or say "shared x10". (Quality)
- check_overlap.py was not re-run: it only runs inside a build, which the review did not do.

## Questions for the team
1. **BE lead:** how many BE engineers and P&R machines/licences in Final days 6 to 11? Can a v1.0 run with logic opt + scan fit in Stable days 12 to 14.5?
2. **FE lead:** how many signoff corners, and do extraction + multi-corner STA/SI turn around in 1.25 days with overnight runs? How long is one BE → FE → BE handoff in ECO really (decides R16)?
3. **Project lead:** which tapeout day is committed to the customer, are the two Final weekend days approved, and when is the 3- vs 4-week decision?
4. **Customer (via project lead):** which skew boundary conditions can change after the Stable review, clock-side or only I/O data-path?
5. **DFT lead:** are MBIST and at-speed test in scope (on-chip clock controllers affect CTS/skew)? Coverage target and fault models? Do JTAG boundary-scan cells sit on the skew-critical I/O channels?
