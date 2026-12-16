# Page catalog, wording, customer and Korean rules

Titles are headlines that state the conclusion, not the topic ("Final Is at Least Half a Day Late, Likely 1.5 to 2.5 Days", "Extra Time Settles the Most Risks When It Goes into Final"). Title Case in English. Subtitle = scope + basis + "estimates". Plain English, short sentences, for someone who skims.

## Flow template (`RTL_FE_BE_Implementation_Flow_TEMPLATE_v<N>`)

1. **Flow** – title "RTL / FE / DFT / BE Implementation Flow"; subtitle "Project: <name> | Process: <node> | One P&R run = 24 hours | All weeks are placeholders, counted from kickoff (W0)". Header Month 1..14 / W0..W52. Milestones: Kickoff, RTL v0.5, RTL freeze, Scan netlist, Route done, ECO cut-off, Signoff done, Tapeout. No risk tags.
2. **Handoffs 1–4** (10 rows each) – columns: ID 0.65, From 1.05, To 1.05, Deliverable 3.1, Check before handoff 2.6, Sending task 2.0, Receiving task 2.0, Ready 0.8, Needed 0.9, Slack (weeks) 1.25, Owner 0.9 (`<TBD>`).
3. **Iterations** – "Repeating Work": Work, Rounds (xN), Teams, What repeats, What starts another round, Done when, Weeks (W a to W b), Days per round (= weeks × 5 / N). Critical loops (customer review, timing ECO, DFT coverage fix, IR loop) rows pink #FBD9D5.

## Phase plan, internal (`Three_Phase_<W>Week_Plan_v<N>`), page order

1. **Risks** – headline overrun. Three key-number tiles (e.g. "1.5 to 2.5 days late, likely, in Final: new vectors or FE-BE waits" / "45 days in one chain: any late phase moves tapeout" / "1 round of the IR loop at most fits in each phase"). Then one row per risk, sorted by impact: R tag, risk name (13 pt bold) + basis line (11 pt grey), a bar (0.3 in per day; solid red = sure part, pale = "up to"), "+lo to hi" in 15 pt dark red, and "What we need to avoid it". Bottom line: the decision needed (e.g. "Decision needed: approve two weekend days in Final.") and how parallel risks combine.
2. **IR loop** – headline (e.g. "With New Vectors, Even One IR Round Does Not Fit in Final"). Table: Step, Owner, Hands over, Days, then one column per phase with day ranges; summary rows: one full round, rounds that fit, R12 new vectors, R11 second round, R11 + R12.
3. **One page per phase** – title "<Phase> Phase: <W> Weeks" (or the overrun headline), days "Day 1..Day N", weeks "Week 1..". Legend note explains P&R timing, xN fits, IR loop start, R.
4. **Customer reviews** – columns: Review 2.6, When 3.0, What you receive 3.6, Reply 2.2, What the reply means 2.5, If not OK 2.4. Rows: Targets (by kickoff), round reviews per phase (count, days, "silence = no comment" within 1 day), Final rounds with a named daily reviewer, **Last day for changes** (clock-tree skew: Stable review; I/O skew: Final day 6; margins: Final day 9; "proposed, to agree at kickoff"), each phase review (written OK), Final acceptance (and cost if not OK). Text block below: total plan length, signoff day, tapeout day (likely range), what we need from the customer, re-review if layout changes after acceptance.
5. **Scorecard** – same eight measures every phase: worst clock skew per clock; worst input skew; worst output skew (within and across channels); worst setup slack and worst hold slack (all corners and modes); timing violations left ("0 (waivers in writing)"); worst dynamic IR drop with vectors; DFT test coverage. Columns: Measure, Target ("To be agreed" in amber), Initial review, Stable review, Final report (gate text: "Reported; gap to target known" / "Within agreed margin of target" / "Must meet target"). Glossary block underneath (see risks-reviews.md).
6. **Risk details** and **Risk details 2** (8 rows each) – columns: ID 0.75, Level 1.05 (High red / Medium amber / Low green), Risk 1.9, Why 3.2, Days late 1.35, How to avoid it 3.15, If it happens 2.2, Owner 1.3, Decide by 1.4 (phase + day). Subtitle: "Owners and dates are suggestions."
7. **Handoffs <Phase>** and **(continued)** for each phase – columns: ID, From, To, Deliverable, Sending task, Receiving task, Ready, Needed, Slack. Subtitle: "Day 8 = the end of chart column Day 8. Slack = needed minus ready. Orange ID: critical, numbered on the chart. Yellow: no slack. Red: arrives after the receiving task starts." Merge rows that go to two tasks the same day.

## Customer copy (`…_Customer`)

Same build script with the `customer` flag. Keep: Risks, IR loop, phase pages, Customer reviews, Scorecard, Risk details 1 and 2. Remove: Handoffs pages, H# badges and the "Critical handoff" legend entry, every "Internal use" mark. Keep the real overrun, R tags, "N fits" badges, "X day late" box, change cut-offs and late-change costs: **the customer sees the same risk sizes as the team**. Reword only internal asks: "Decision needed: approve …" → "Under discussion: …". Put an overrun note under the last phase chart ("Final has a 3-week target. It is half a day over today and likely 1.5 to 2.5 days over, mainly because new IR vectors are very likely needed."). Check for placeholders, blame, internal team problems, unexplained jargon, estimates that read as commitments. Producing the copy is not sending it: never send files to anyone.

## Option plan (`Three_Phase_4Week_Plan_v<N>`)

Pages: Comparison, Options, Extra week, phase pages, Handoffs per phase.
- **Comparison**: headline "A Fourth Week Settles X of 16 Risks, One at a Time; Y Stay Late". Tiles (settled / spare days in Final / total weeks to tapeout). Per risk: two bars (red = current length, green = new length; pale = up to), text "a to b; c to d at 4 weeks", what the extra week does, result chip Settled / Settled if small / Still late. Settled risks are green on the phase pages too.
- **Options**: table of length options (e.g. 3+3+3, 3+3+4, 3+4+4, 3+3+5, 4+4+4): Total, Spare days in Final, Risks settled, What you gain, What stays open; green row = most settled for its length.
- **Extra week**: per phase, what the old length does, what the new length does, reserve days, risks this helps.

## Single-phase plan (`Final_Phase_<W>Week_Plan_v<N>`)

Pages: phase page (e.g. "Final Phase: 4 Weeks, No Reserve Days"), **Changes** (Work, old plan, this plan, Days ±, What it buys; reserve row in red), **Risks** ("Without Reserve, Most Risks Move Tapeout Again": Risk, What happens, Days late old, Days late new, Why; green fits / yellow late only if large / red late), Handoffs.

## Korean copy (`…_KR`, `…_Customer_KR`)

- Translate: page titles, subtitles, legend labels and notes, all table pages (Risks, IR loop, Customer reviews, Scorecard, Risk details, Handoffs, Iterations, Comparison, Options, Changes), text blocks.
- Do not translate: timeline chart text (task bars, arrow labels, xN / H / R badges, milestones, week/day headers stay English).
- Keep technical terms in English: RTL, FE, BE, DFT, SDC, SDF, SPEF, VCD, STA, SI, LEC, ECO, CTS, P&R, IR, EM, DRC, LVS, ANT, ATPG, JTAG, GDS, PDK, skew, floorplan, netlist, corner, derate, signoff, tapeout, working day, round.
- Examples: "Initial Phase: 3 Weeks" → "Initial 단계: 3주"; "Durations and rounds are estimates" → "기간과 round 수는 추정치"; "Final Is at Least Half a Day Late, Likely 1.5 to 2.5 Days" → "Final은 최소 반나절, 1.5~2.5일 지연 예상"; "Arrives 0.5 d in" → "0.5일 늦게 도착"; "W3 to W5" → "W3~W5".
- File names end with `_KR` after any `_Customer`. Rebuild until no untranslated string remains; check Hangul text fits (wider than Latin).
