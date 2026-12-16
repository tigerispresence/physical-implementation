# Skills for implementation-plan charts

Five skills, in SKILL.md format (Claude Code / Agent Skills). Another AI tool can follow them as plain instructions: start with `implementation-plan/SKILL.md`; it points to the others.

| Skill | Use it for | Scripts |
|---|---|---|
| `implementation-plan/` | The whole job: inputs, flow model, pages, rules, building flow templates, N-week phase plans, option plans, customer copies | `scripts/run_build.py`, `scripts/flowlib.py`, `scripts/check_overlap.py`, `examples/build_*.py` (final project versions) |
| `visio-chart/` | Writing the .vsdx without Visio | `scripts/vsdx_writer.py` (standard library only) |
| `pptx-export/` | The matching .pptx (standing rule: every Visio file has one) | `scripts/export_pptx.py` (python-pptx) |
| `korean-copy/` | `_KR` copies | `data/ko_terms.json`, `data/ko_rules.json` |
| `chart-review/` | Self-check and the five reviewer roles | `scripts/read_chart.py`, `agents/*.md`, `project-facts.example.md` |

Quick start (python3 with python-pptx, lxml, Pillow; Arial or Liberation Sans; LibreOffice + pdftoppm for pictures):

```bash
S=/path/to/skills
python3 -B $S/implementation-plan/scripts/run_build.py $S/implementation-plan/examples/build_3phase_v18.py Test_3Week
python3 -B $S/implementation-plan/scripts/run_build.py $S/implementation-plan/examples/build_3phase_v18.py Test_3Week_Customer customer
python3 -B $S/implementation-plan/scripts/run_build.py $S/implementation-plan/examples/build_3phase_v18.py Test_3Week_KR --ko
python3 $S/chart-review/scripts/read_chart.py Test_3Week
```
Tested 2026-12-16 on Linux: all four example scripts, the customer copy and the Korean copy build; the outputs open in LibreOffice and match the project's final charts. Not yet opened in Microsoft Visio itself.

To install as Claude Code skills: copy each folder to `~/.claude/skills/<name>/` (or `.claude/skills/` in a project).
