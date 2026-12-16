# Visual spec (match this exactly)

Units are inches on the Visio page; y grows upward (Visio convention). Font: Arial (Bold for task text, labels, headers). Korean: Malgun Gothic metrics, 0.95 em per Hangul character.

## Page

- Visio page 17 × 11 in. Timeline pages are trimmed by 1.1 in at the bottom (height 9.9) and all shapes moved down 1.1.
- Title at (0.35, 10.36), 24 pt bold, left aligned. Subtitle at (0.35, 10.10), 11.5 pt, grey #555555, left aligned. Subtitle pattern, separated by `   |   `: `Internal use | Goal: … | 3 weeks = 15 working days, weekends not counted | Durations and rounds are estimates`.
- Timeline area: X0 = 2.15 to X1 = 16.65; top of rows YTOP = 8.86; row height RH = 0.68; task bar height BH = 0.44; 10 rows.
- Week header row at y 9.80 (h 0.27, 12 pt bold white on #3C4754). Day sub-header at y 9.55 (h 0.25, 11 pt on #E9ECEF). Template uses "Month n" / "W n" instead.
- Thin vertical grid lines (#D5D9DE, 0.008 in) at every day (or every 4 weeks in the template).
- Milestone strip: label "Milestones" at y 8.95, black diamonds (0.22 in) at y 9.40, milestone text 11 pt bold under them; the first is left aligned, one near the right edge is pulled inside.
- Legend at y 1.79: team colour chips, Milestone, "Same team" (grey arrow), "Team handoff" (orange arrow), "Critical handoff" (H1 badge, omitted in customer copies), "Critical loop" (pink box), "xN Repeats N times" (dashed box), "Risk" (R1 tag). Note line under it at y 1.44, 11 pt grey: one or two sentences explaining P&R run time, "xN fits", where the IR loop starts, "R: see Risk details", "3 h: fill, merge, extract".

## Colours

| Use | Colour |
|---|---|
| RTL / FE / DFT / BE / Customer task and lane | #2F6DB5 / #7A4FA3 / #A8437F / #2E8B57 / #5B6472 |
| Row tints | #EEF4FB / #F4EFF9 / #FAEEF5 / #EEF8F2 / #F1F2F4 |
| Handoff arrow / label text | #D9822B / #A0500A |
| Same-team arrow | #555555, 1 pt |
| Critical loop fill / frame | #F4A79E / #9B0F0F, 3 pt |
| Normal loop frame | #777777, 1 pt, dashed, no fill |
| Late / over / reject | #E0301E (hot), #9B0F0F (very hot) |
| Risk tag | yellow #FFD400 with black 1.5 pt border; settled risk #BFE5C8 |
| Table header | #3C4754 white bold |
| Slack cells | red #F5B7B1 (late), amber #FCF3CF (zero / needed first), green #D5F0DC (positive) |
| Critical handoff ID cell | #F6C58F |
| Key-number tiles | bad #FBE3E0 with dark-red number; good #DDF1E2 with #1E6B3A number |

## Shapes

- **Task bar**: rectangle, team colour, no line, white bold text, centred, no margins; width = time span − gap (0.18 in phase plans, 0.07 in the template, 0.12 in 4-week plans). Font fitted: start 12.5 pt, step down 0.5 pt to 9.5 pt; at most 2 lines; if still too wide, shorten the text.
- **Repeat box**: drawn behind tasks; spans its rows with 0.04 (critical) / 0.09 (normal) inset. Badge `xN` (or "1 fits", "0 fits", "1 + new vectors") 0.22 in tall, 11.5 pt bold white on #9B0F0F (critical) or #666666, placed at the box's top, bottom, middle or left corner as given.
- **H# badge**: orange ellipse 0.40 × 0.22, white bold 10.5 pt, white outline; sits on the handoff arrow at the lane edge it crosses.
- **Handoff label**: short deliverable name, 11 pt bold #A0500A, next to the arrow at the crossed lane edge.
- **Risk tag**: rectangle 0.40 × 0.22, 11.5 pt bold, placed at a task corner (`tl`, `tr`, `bl`, `bc`, `tc`, `to` outside-left ...). R10, R14, R15 sit on the bottom edge of the customer round-review box.
- **Overrun marks** (when the phase is over target): extra column with a red "Over" header, red 0.03 in line at the target day, red "0.5 day late" box on the lane where the overrun appears.
- **Reject path**: dashed 1.5 pt #E0301E arrow from the acceptance task up to timing ECO, label "If rejected" 11 pt bold #9B0F0F.

## Routing (no line through a box)

Every connector is orthogonal and glued to connection points (left, right, top, bottom middle, plus extra pins added at the exact x where a vertical line leaves or enters a box). Choose one style per arrow:

- default: right side of sender → horizontal → vertical at x = sender end (minus half gap) → horizontal → left side of receiver;
- `v`: straight vertical between overlapping boxes at x = middle of their overlap, or at a given `x` (use for every-round handoffs; `both` gives a double-headed arrow);
- `into`: leave sender's right side, run horizontally, drop vertically into the receiver's top or bottom at x;
- `out`: leave sender's top at x, run vertically, enter receiver's left side;
- `path (t0, y, t1)`: leave sender at t0, run horizontally at height y, enter receiver at t1 (for routes that must go around boxes).

After drawing, test every segment against every other box (except its own two): a segment that enters a box by more than 0.01 in is a defect (`THROUGH`). Also avoid running along a repeat-box frame and ending on a frame instead of the box. Move `x`, `e` or switch style until clean. Keep two tasks on one row from overlapping in time (`OVERLAP`).

## Tables

Native tables (in PPTX) / grid of rectangles (in Visio), top at y 9.62, header row 0.38 in, body rows 0.34–0.95 in depending on text; 11 pt, left aligned, margins 0.06 / 0.04 in, borders #C8CDD2 0.75 pt, alternate row fill #FFFFFF / #F6F7F9. Team columns use team tint fill and team colour text.

## PowerPoint mapping

- 16:9, 13.333 × 7.5 in. Keep the Visio band y 1.42 … 10.88; scale K = 7.5 / 9.46; centre horizontally.
- Font size = Visio pt × K, rounded to 0.5, minimum 9 pt for text ≥ 11 pt in Visio (8 pt otherwise). Task, badge, risk and lane text keep the exact scaled size so they stay inside their boxes. Badges (H#, xN) never wrap.
- Connectors are glued (Visio pins left/right/top/bottom → PPT connection sites 1/3/0/2).
- Tables with more than 10 rows use 9 pt; narrow columns are widened to at least 0.7 / 1.0 / 1.3 in and the widest column gives the space back.
- Known limit to avoid: H badges at 8 pt and the "Cust." lane label at 7.5 pt are below the 9 pt slide readability rule; if your layout allows, enlarge them.
