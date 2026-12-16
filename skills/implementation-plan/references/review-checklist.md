# Self-check before delivery, and the reviewer roles

## Self-check (all must pass)

Files
- [ ] `.vsdx` and `.pptx` exist under the same new versioned name; no earlier file was overwritten.
- [ ] Same pages, same order, same text in both (titles may differ only by slide wording).
- [ ] No `<placeholder>` left in a project chart (allowed only in the template).
- [ ] `_Customer`: no Handoffs pages, no H# badges, no "Internal use"; same risk sizes as internal.
- [ ] `_KR`: no untranslated table / title text; chart text unchanged; Hangul fits.

Drawing
- [ ] No arrow through a box, along a frame, or ending on a frame; no overlapping tasks on one row.
- [ ] No clipped or spilling text; slide text ≥ 9 pt except known badges.
- [ ] Every H# on a chart is in its Handoffs table and the reverse; every R# on a chart is on Risks / Risk details and the reverse.
- [ ] Legend matches what is drawn (no H entry in customer copy; R entry only if risks shown).
- [ ] Repeated work shown only as xN boxes; timing ECO box critical and most prominent.

Flow logic
- [ ] DFT round trip in every phase: DFT IP RTL → BE logic opt → netlist → DFT stitch → scan netlist + scan DEF → BE; scan SDC → FE merge; LEC go / stop before P&R is kept.
- [ ] After every functional ECO: DFT re-stitch → BE, patterns updated.
- [ ] FE writes the ECO script, BE runs it; BE logic opt (no FE final synthesis).
- [ ] IR loop SDF → sim → dynamic IR → P&R fix → IR recheck, with new vectors accounted for; final vectors + final IR on the final layout.
- [ ] Customer review every round, phase OKs in writing, acceptance before tapeout, reject path drawn.
- [ ] Signoff after the last layout change: STA / SI all corners and modes, skew, LEC, DRC / LVS / ANT, EM / IR, gate and DFT SDF sims.
- [ ] Trial results in Initial / Stable labelled "(trial)".

Numbers
- [ ] Slack, days per round, "N fits", overrun, risk days, signoff / tapeout days recomputed by the script, and headline matches the pages.
- [ ] Every estimate is marked as an estimate; only user-given facts are stated as facts.

## Reviewer roles (run in parallel for a full review; they report, never edit)

Each reads the project facts file first and reports: one-line verdict (Ready / Ready after fixes / Not ready), at most 8 findings (severity Must fix / Should fix / Minor, where, what it causes, fix, whether it rests on an estimate), at most 3 questions naming who should answer.

1. **pd-timing-reviewer** – inputs before each BE task; skew target agreed, CTS plan, check right after CTS; P&R and ECO rounds fit including extraction and STA; ECO round complete (fix, route, extract, STA / SI all corners, LEC; hold after CTS); SDC versions incl. scan modes; full signoff on the final database; what each phase locks.
2. **dft-reviewer** – the three-step round trip per phase; stitched netlist + scan DEF to BE, scan constraints to the SDC owner, LEC on stitched netlist; re-stitch after ECOs; ATPG from stitched netlist and revalidated on final; SDF sim after last timing ECO; test-mode skew / hold; DFT signoff and JTAG; DFT ownership visible. Ask about MBIST, coverage target, at-speed; don't report them missing.
3. **schedule-risk-reviewer** – critical path and slack per phase; recompute handoff slack; window ÷ rounds vs round need; phase boundary releases; people / machine overlaps and unstated overnight or weekend work; each risk complete and its days recomputed; missing or overstated risks; estimates marked.
4. **customer-reviewer** – one-minute message (when timing is ready, what I must do, biggest risk); each review's input, form, timing, approval and rejection path; requirement visible and progress across phases; hardest questions; safe to send (placeholders, jargon, blame, unmarked estimates).
5. **chart-quality-checker** – pair match, readability, consistency of colours / lanes / IDs / legend / units, completeness, focus (handoffs and main risk visible in seconds), nothing lost from the previous version.

Merge: join duplicates, credit reviewers, show disagreements, verify surprising numbers against the file, give one verdict, top 5 findings, the rest as a short list, then questions. Fixes go into a new version only when the user asks.
