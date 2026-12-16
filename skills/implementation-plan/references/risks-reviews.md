# Risk catalog, sizing, customer reviews, glossary

## Sizing rules

- Days late = time to redo the affected work at this plan's durations + the overrun already in the phase (e.g. +0.5). Show "+lo" (sure) and "to hi" (up to).
- Use the build tables: `rd` = ECO window / rounds (one ECO round), `pr` = P&R window / 2 (one P&R round + checks), `mg` = merge (0.5), `rr` = final signoff length, `cu` = customer acceptance length.
- Risks on parallel paths into the same merge point: take the larger, not the sum, and say so on the page.
- Round half up to 0.1, drop trailing zeros ("+1.5", "+4 to 14").
- With extra time or reserve R days: new days late = max(0, old − R); classify Settled (hi = 0), Settled if small (lo = 0), Still late.
- Every risk needs: cause, trigger / decide-by date (phase + day), effect in days, mitigation, fallback ("If it happens"), owner (suggested lead).

## Default catalog (reference sizes for 3-week Final; recompute for your plan)

| ID | Level | Risk | Basis | Days late | Avoid it | If it happens | Owner | Decide by |
|---|---|---|---|---|---|---|---|---|
| R1 | High | RTL bug found late in Final | rebuild restarts at logic opt | +4 (spare-cell ECO) to 14 | test and freeze RTL in Stable; spare cells | spare-cell ECO, else rebuild | RTL lead | Final day 6 |
| R2 | High | P&R of the final RTL misses skew or timing | first full P&R of v1.0 is in Final; a run costs 24 h + a day of checks | +pr to pr+ECO window | placement / CTS trial of v1.0 in Stable | agree which clocks / I/O channels can relax | FE, BE | Final day 6 |
| R3 | High | Full signoff, gate or DFT sim fails | 2 days for every check, no time to fix | +rd+mg+rr | hold machines and licenses; trial fill in Stable | move tapeout or waive in writing | FE, BE | Final day 13.5 |
| R4 | High | Timing ECO rounds | 4 rounds in 5 days; fails if a round > 1.25 d | +rd a round, plus the 0.5 | overnight multi-corner STA, scripted launches, evening cover | waive non-timing violations | FE, BE | Final day 9 |
| R5 | High | RTL, SDC or DFT IP late | all feed logic opt on day 1 | +1 per day late | releases gated on regression, lint, trial synth | start on last good release | RTL, DFT | Stable day 13.5 |
| R6 | Low | Wrong macro list | floorplan restarts | 0.5 to 1, Initial | macro list before kickoff | area estimate | RTL lead | Initial day 1.5 |
| R7 | Medium | Scan rule error after logic opt | P&R starts before LEC passes; a fail loses 24 h | +2.5 | check scan rules on DFT IP RTL each phase | fix rules, repeat both steps | DFT lead | Final day 2 |
| R8 | High | Final timing misses the agreed limit | found at last review | +rd+mg+rr+cu | agree skew and slack limits; compare at each phase exit | re-run signoff and SDF / DFT sims; date or waiver | Project lead | Kickoff |
| R9 | Medium | DRC or static EM / IR not clean | three BE streams at once; staffing to confirm | +rd, plus the 0.5 | track counts from Initial; one owner | waive with foundry | BE lead | Final day 9 |
| R10 | High | Work waits for customer replies | N round reviews with no wait time in plan | +1 to +rounds | round reviews do not stop work | one blocking review per phase | Project lead | Kickoff |
| R11 | High | Dynamic IR needs a second round | 4.5 days a round, 6 with new vectors | +4 to 7 | fix power grid in Initial / Stable; agree peak-power tests | waive small misses or move tapeout | RTL, BE | Final day 9.5 |
| R12 | High | New IR vectors needed (very likely) | P&R fix → new SDF + sim, 1.5 days | +1.5 | choose peak-power vectors in Stable; script the re-run | weekend days | RTL, BE | Stable day 13.5 |
| R13 | High | DFT coverage needs an RTL change in Final | Stable checks a trial netlist only | +2 (ECO) to 6 (rebuild) | trial coverage check before freeze; late fixes by ECO | test points by ECO or accept lower coverage | DFT, RTL | Stable day 14.25 |
| R14 | High | Customer changes timing margins | uncertainty / derates touch every path | +rd to rd+mg+rr+cu | agree expected changes at Stable review; cut-off Final day 9 | FE updates SDC; fix new violations only | FE lead | Stable day 12 |
| R15 | High | Customer changes skew boundary conditions | may need CTS or P&R again | +pr to pr+ECO window | cut-off: clock side by Stable review, I/O by Final day 6 | I/O: ECO first; clock side: CTS and P&R again | FE, BE | Stable day 12 |
| R16 | High | FE and BE wait on each other in timing ECO | 8 handoffs; a missed evening launch loses a night | +1 to 2 | same-hour handoff, scripted STA start, evening cover | start next STA on unfinished corners | FE, BE | Stable day 13.5 |

Tag each risk on the task it hits (R1 on Func. ECO, R2 on P&R, R3 on final STA, R4 on timing ECO, R7 on logic opt, R8 on acceptance, R9 on DRC, R11 on final IR, R12 on IR recheck, R13 on ATPG, R16 on STA; R10 / R14 / R15 on the customer review box).

## Customer review rules

- Targets (margins, derates, skew limits and boundary conditions) are needed before kickoff.
- Round reviews: one-page timing + clock + I/O skew summary each round; reply within 1 working day; silence = no comment; work continues.
- Phase reviews: written OK; Final waits one day for each day of delay in agreement.
- Final: a named reviewer daily during ECO rounds; acceptance in writing; rejection sends work back to timing ECO (cost about 5 days or a waiver).
- Cut-offs (proposed, agree at kickoff): clock-tree skew conditions by Stable review, I/O skew conditions by Final day 6, margins by Final day 9. Later changes cost the R14 / R15 days.
- Any layout change after acceptance → timing and skew reviewed again (about 1 day).

## Glossary block (Scorecard page)

Modes (functional, scan shift / capture, JTAG); CTS; clock skew; input / output skew (spread of arrival times across signals of a multi-channel interface); ECO; LEC; SDF; SPEF; SDC; ATPG; ANT; EM / IR; dynamic IR drop (with VCD activity); corner; RTL; FE; BE; DFT; P&R; STA / SI; DRC / LVS; CDC / RDC; derate; PDK; GDS; JTAG; FP; VCD; Func. ECO; Opt netlist; Scan SDC; Go / stop; xN.
