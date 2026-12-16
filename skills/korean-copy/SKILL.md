---
name: korean-copy
description: Make the Korean (_KR) copy of an implementation chart (.vsdx + .pptx) - titles, subtitles, legend notes and table pages in Korean with technical terms in English, timeline chart text unchanged. Use when the user asks for a Korean version of a template, phase plan or customer copy.
---

# Korean (_KR) copies

## What is translated

| Translate to Korean | Keep in English |
|---|---|
| Page titles and subtitles | All text on the timeline itself: task bars, arrow labels, H# / xN / R badges, milestones, week / day headers, lane and row labels |
| Legend labels and the note line | Technical terms inside Korean sentences (list below) |
| Every table page: Risks, IR loop, Customer reviews, Scorecard + glossary, Risk details, Handoffs, Iterations, Comparison, Options, Extra week, Changes | File and version names |

Technical terms kept in English: RTL, FE, BE, DFT, SDC, SDF, SPEF, VCD, GDS, PDK, DEF, STA, SI, LEC, ECO, CTS, P&R, IR, EM, DRC, LVS, ANT, ATPG, JTAG, MBIST, CDC, RDC, skew, clock tree, floorplan, netlist, corner, derate, margin, signoff, tapeout, round, working day, Initial / Stable / Final, Day N, W N, scan stitch, logic opt, regression, coverage.

## Style

- Short noun-ending phrases, report style: "…검증", "…고정", "기간과 round 수는 추정치".
- Phase = "단계": "Initial Phase: 3 Weeks" → "Initial 단계: 3주". Weeks "주", days "일", half a day "반나절".
- Ranges with a tilde: "1.5 to 2.5 days" → "1.5~2.5일"; "W3 to W5" → "W3~W5"; "Arrives 0.5 d in" → "0.5일 늦게 도착".
- Headlines keep their conclusion: "Final Is at Least Half a Day Late, Likely 1.5 to 2.5 Days" → "Final은 최소 반나절, 1.5~2.5일 지연 예상".
- "Internal use" → "내부용"; "Durations and rounds are estimates" → "기간과 round 수는 추정치"; "3 weeks = 15 working days, weekends not counted" → "3주 = 15 working day, 주말 제외".
- Customer copy wording stays as polite statements, no internal asks ("Under discussion" → "협의 중").

## How (project scripts)

Translations are data, not code: `data/ko_terms.json` (exact English string → Korean) and `data/ko_rules.json` (regex → replacement, for strings with numbers). `flowlib.ko()` looks up every title, subtitle, label and table cell when `F.KO` is set; timeline pages are skipped (`p.tl`).

```bash
R=<skills>/implementation-plan/scripts/run_build.py
python3 -B $R build_3phase_v19.py Three_Phase_3Week_Plan_v19_KR --ko --collect      # lists new strings in ko_missing.json
#   add each missing string to data/ko_terms.json (or a rule to ko_rules.json)
python3 -B $R build_3phase_v19.py Three_Phase_3Week_Plan_v19_KR --ko                # writes .vsdx + .pptx
python3 -B $R build_3phase_v19.py Three_Phase_3Week_Plan_v19_Customer_KR customer --ko
```
Repeat until `UNTRANSLATED` lists nothing new. It can list strings that are already Korean output made only of English terms (e.g. "Netlist, SDF, congestion report"); those are fine, but check each one.

## Without the project scripts

Build the English pages first, then replace text by the same table of exact strings and patterns, only on title / subtitle / legend / table shapes, never on timeline shapes. Use the same keys in both the Visio and PowerPoint outputs so both copies stay identical.

## Fit and check

- Hangul is wider: measure 0.95 em per Hangul character (Malgun Gothic) when fitting text; shrink to the same minimum sizes as English (9.5 pt task text, 9 pt slides) and shorten the Korean if it still does not fit.
- File names: `<Name>_KR`, and `<Name>_Customer_KR` for the customer copy. Same versions as the English files.
- The overlap checker must be clean; render both files and look at every table page; confirm that timeline pages are identical to the English copy.
- Deliver each `_KR` pair next to its English pair.
