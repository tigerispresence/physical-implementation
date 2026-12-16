# Physical implementation flow charts

RTL / FE / DFT / BE implementation flow charts and phase plans, as Visio (.vsdx) and PowerPoint (.pptx), with the Python scripts that build them.

Files:
- Template: `RTL_FE_BE_Implementation_Flow_TEMPLATE_v18` (Korean: `_KR`)
- 3-week phase plan: `Three_Phase_3Week_Plan_v18`, customer copy `Three_Phase_3Week_Plan_v18_Customer` (Korean: `_KR`)
- 4-week phase plan: `Three_Phase_4Week_Plan_v4` (Korean: `_KR`)
- Final phase only, 4 weeks, no reserve days: `Final_Phase_4Week_Plan_v1` (Korean: `_KR`); the 3 reserve days of v4 go into one more ECO round, signoff, customer acceptance and the tapeout package
- Template v18: connector lines rerouted so no line runs along a loop frame or ends on a frame instead of its box; everything else as v17.
- Review and change notes: `Final_Check_2_Review_2026-12-12.md`, `Changes_v18_2026-12-12.md`

Build (needs the local visio-mcp environment; paths in the scripts point to it):
- `build_chart_v18.py <name>`, `build_3phase_v18.py <name> [customer]`, `build_4week_v4.py <name>`, `build_final4w_v1.py <name>`
- Korean copy: `build_ko.py <build script> <name>_KR [customer]` (translations in `ko_terms.json`, `ko_rules.json`)

All durations, round counts and risk sizes are estimates. Only the final versions are kept here; older numbered versions were removed.
`.claude/` holds the chart reviewer agents and the `/review-charts` skill.

Skills: `skills/` holds SKILL.md instructions (main skill `implementation-plan`, plus `visio-chart`, `pptx-export`, `korean-copy`, `chart-review`) that let another AI tool build similar plans. They include a stand-alone .vsdx writer and run the build scripts without the visio-mcp environment; see `skills/README.md`.
