---
name: visio-chart
description: Write Visio .vsdx diagrams (swimlane timelines, flow schematics, tables) from Python without Visio installed, using the stand-alone vsdx_writer in this skill. Use whenever a plan or flow chart must be delivered as a Visio file.
---

# Visio (.vsdx) charts without Visio

`scripts/vsdx_writer.py` writes a valid VSDX package (OPC zip) with only the Python standard library. It has the same API as the visio-mcp `vsdx_writer` that the project's `flowlib` was written for, so the implementation-plan build scripts run on it unchanged.

## Rules

1. A `.vsdx` is never delivered alone: always also write the matching `.pptx` (skill **pptx-export**) with the same base name, pages and text.
2. New file per change: `<Name>_v<N>.vsdx`. Refuse to write if the file exists.
3. Draw from tables (tasks, links, handoffs) in a build script; never hand-place shapes in a GUI. The script is the source of truth for both files.
4. Clear the document creator (`<dc:creator></dc:creator>`); no tool names in file properties.
5. Check the picture of every page before delivering (see "Check" below).

## API (inches, origin bottom-left, y up, x/y = shape centre)

```python
import sys; sys.path.insert(0, "<skills>/visio-chart/scripts")
from vsdx_writer import Page, ShapeSpec, ConnSpec, Geom, save

p = Page("Final phase", 17, 11)                       # page name shows as the Visio tab
rect = lambda: [Geom().poly([(0,0),(1,0),(1,1),(0,1)])]
a = p.add(ShapeSpec(x=3, y=8, w=2, h=.44, geoms=rect(), text="Logic\nopt", font_pt=12.5, bold=True,
                    fill="#2E8B57", line="none", text_color="#FFFFFF", text_margin=(0,0), name="Task Logic opt"))
b = p.add(ShapeSpec(x=6, y=7, w=2, h=.44, text="Scan\nstitch", fill="#A8437F", line="none", text_color="#FFFFFF", name="Task Scan stitch"))
# pins: default [(0,.5) left, (1,.5) right, (.5,1) top, (.5,0) bottom]; append more as fractions of the box
p.connect(ConnSpec(route=[(4,8),(4.9,8),(4.9,7),(5,7)], src=(a,1), dst=(b,0), line="#D9822B", line_pt=2, end_arrow=4))
save([p], "Example_v1.vsdx", "Example title")
```

ShapeSpec fields: `geoms` (list of Geom; `Geom().ellipse(.5,.5,.5,.5)` for circles, `Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])` for a diamond), `text` (`\n` for line breaks), `font_pt`, `bold`, `font` (default Arial), `fill` / `line` (`"#RRGGBB"` or `"none"`), `line_pt`, `dash`, `text_color`, `text_align` (0 left, 1 centre), `valign` (0 top, 1 middle), `text_margin` (left, right inches), `pins`, `name`, `angle` (degrees), `data` (dict → Shape Data, e.g. `{"Start": "Day 6", "End": "Day 14"}` so reviewers can read task days).

ConnSpec fields: `route` (list of points; orthogonal segments only), `src` / `dst` = (shape, pin index) for glue, `line`, `line_pt`, `dash`, `begin_arrow` / `end_arrow` (4 = filled arrow, 0 = none), `straight`.

How it is stored: each shape is a 2-D shape with Geometry, Character, Paragraph, TextBlock and Connection sections; each connector is a 1-D shape whose Begin/End are the first and last route points, with the polyline in its geometry (so it opens exactly as drawn) and `<Connect>` rows gluing its ends to the pins. Z-order = order of `_shape_xml` then `_conn_xml` output; wrap `vsdx_writer._conn_xml` to append shapes after the last connector when badges must sit above lines (flowlib's `write()` does this).

## Layout conventions for implementation charts

Use `references/visual-spec.md` of the **implementation-plan** skill: 17 × 11 in page, lanes on the left, timeline X0 = 2.15 … X1 = 16.65, rows 0.68 in, bars 0.44 in, Arial, team colours, H# ellipse badges, xN badges, yellow R tags. Timeline pages are trimmed by 1.1 in at the bottom. Names matter: prefix shapes `Task …`, `Handoff H…`, `Risk R…`, `Rounds badge`, `Repeats`, `Lane …`, `Milestone` so the overlap checker and the PowerPoint exporter treat them correctly.

## Routing so no line crosses a box

- Only horizontal and vertical segments. Leave and enter boxes at pins; add a pin at the exact x where a vertical line meets a box top/bottom (`pins.append(((x-s.x)/s.w+.5, 1 or 0))`).
- After each connector, test every segment against every shape except its two ends; any overlap over 0.01 in is a defect. Fix by moving the vertical x, entering from the top/bottom instead of the side, or running at a free height between rows (`path`).
- Don't run a line along a loop frame or end it on a frame; don't put a label where a line passes.

## Check

```bash
soffice --headless --convert-to pdf Example_v1.vsdx && pdftoppm -r 110 -png Example_v1.pdf page
```
Open every PNG and look. LibreOffice's renderer is close but not exact: say "needs a look in Visio" for overlaps under ~0.05 in. Also run `chart-review/scripts/read_chart.py <name>` to dump text, task data and the Visio vs PowerPoint text diff.

## If Visio is on the machine

Open the file once and save: Visio may recompute connector routes (they are glued). If it re-routes a line through a box, give that connector `straight=True` or move its route away from the box and rebuild.
