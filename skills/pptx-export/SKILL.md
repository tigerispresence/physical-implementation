---
name: pptx-export
description: Write the PowerPoint (.pptx) twin of a Visio chart from the same page model - native shapes, glued connectors and native tables on 16:9 slides with the same pages and text. Use every time a .vsdx is produced (standing rule) or when a chart must be presented as slides.
---

# Matching PowerPoint for every Visio chart

Standing rule: every `.vsdx` gets a `.pptx` with the same base name, the same pages in the same order and the same text. Both come from one build script run; never edit one by hand.

`scripts/export_pptx.py` (from the project's `export_pptx_v6.py`) takes the same `Page` objects the Visio writer saves:

```python
from export_pptx import export
export(pages, TABLES, "Name_v3.pptx", on_top=lambda s: s.name.startswith(("Handoff H", "Risk R")), title="Three-Phase Implementation Plan")
```
- `pages`: list of `vsdx_writer.Page`; the first shape on each page must be the title text.
- `TABLES`: `{page name: {"rows": [(values, fills, colours, bold)], "heights": [...], "top": y, "widths": [...]}}`; a page listed here becomes a title + subtitle + native table (+ any shape named `Terms`).
- `on_top`: shapes drawn after the connectors (badges above lines).
The implementation-plan `flowlib.write()` calls it for you.

## Exact mapping

- Slide 16:9, 13.333 × 7.5 in. The Visio band y = 1.42 … 10.88 in is kept; scale K = 7.5 / 9.46; centred horizontally; title at Visio y 10.82, 22 pt bold, left.
- Rectangles, ellipses (ovals), diamonds and freeforms become native auto-shapes; plain labels (no fill, no line) become text boxes. Theme font replaced by Arial (on Mac and Windows).
- Font size = Visio pt × K, rounded to 0.5 pt, at least 9 pt for text that was ≥ 11 pt in Visio (else 8). Shapes named `Task`, `Handoff H`, `Risk R`, `Rounds`, `Lane` keep the exact scaled size so their text stays inside; H# / xN badges never wrap.
- Connectors are native and glued: Visio pins left/right/top/bottom → PowerPoint sites 1/3/0/2. 2 points → straight, 3 → bentConnector2, 4 → elbow with `adj1` at the middle segment. A 3-point route that starts vertically is reversed (PowerPoint's one-bend connector starts sideways). Arrowheads: `triangle`, medium.
- Tables: native, no built-in style, header row first, cell borders #C8CDD2 0.5 pt, margins 0.05 / 0.01 in, middle anchor, 10 pt (9 pt if more than 10 rows), first column bold. Narrow columns widened to ≥ 0.7 / 1.0 / 1.3 in, taken from the widest column; total × 0.97 (some viewers draw tables wide).
- Document properties: title set; author, last-modified-by and comments empty.

## Without the project library

Reproduce the same mapping with `python-pptx` directly: one slide per page (layout "Title Only"), shapes in the Visio z-order, connectors after shapes, badges last. Keep names identical to the Visio shapes.

## Check

1. Same slide count and order as Visio pages; `chart-review/scripts/read_chart.py <name>` prints "only in Visio / only in PowerPoint: nothing" for every page.
2. No shape off the slide; font-size histogram has nothing under 9 pt except H badges (8 pt) and the `Cust.` lane label (known, listed as minor).
3. Render: `soffice --headless --convert-to pdf Name.pptx && pdftoppm -r 110 -png Name.pdf slide` and look at every slide. If it cannot be rendered, say PowerPoint was checked by structure only.
