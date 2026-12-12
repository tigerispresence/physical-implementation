"""Writes the same pages as the Visio file to an editable 16:9 PowerPoint (native shapes, glued connectors, native tables)."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

TOP, BOTTOM, LEGEND_UP = 10.88, 1.42, 0       # part of the 17x11 page that is kept; legend moves up into the empty band
K = 7.5 / (TOP - BOTTOM); XOFF = (13.333 - 17*K) / 2
ly = lambda y: y + LEGEND_UP if y < 0.95 else y
X = lambda x: Inches(XOFF + x*K); Y = lambda y: Inches((TOP - ly(y))*K); L = lambda v: Inches(v*K)
rgb = lambda c: RGBColor.from_string(c.lstrip("#"))
SITE = {0: 1, 1: 3, 2: 0, 3: 2}                 # our pins (left, right, top, bottom) -> PowerPoint connection sites

small = lambda s: bool(s.name) and s.name.startswith(("Task","Handoff H","Risk R","Rounds","Lane"))     # text that must stay inside its box
def _text(sh, s):
    tf = sh.text_frame; tf.word_wrap = len(s.text) > 3      # H / xN badges never wrap
    l, r = s.text_margin or (.03, .03)
    tf.margin_left, tf.margin_right, tf.margin_top, tf.margin_bottom = L(l), L(r), 0, 0
    tf.vertical_anchor = MSO_ANCHOR.TOP if s.valign == 0 else MSO_ANCHOR.MIDDLE
    for i, t in enumerate(s.text.split("\n")):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = PP_ALIGN.LEFT if s.text_align == 0 else PP_ALIGN.CENTER
        run = para.add_run(); run.text = t
        run.font.size = Pt(int((s.font_pt or 9)*K*2)/2 if small(s) else max(9 if (s.font_pt or 9) >= 11 else 8, round((s.font_pt or 9)*K*2)/2)); run.font.bold = bool(s.bold); run.font.color.rgb = rgb(s.text_color or "#000000")

def _shape(slide, s):
    rows = s.geoms[0].rows if s.geoms else []
    pts = [v for k, v in rows if k != "Ellipse"]
    sw, sh_ = s.w, s.h
    x, y, w, h = X(s.x - sw/2), Y(s.y + sh_/2), L(sw), L(sh_)
    kind = MSO_SHAPE.RECTANGLE
    if rows and rows[0][0] == "Ellipse": kind = MSO_SHAPE.OVAL
    elif pts and pts[0] == (.5, 0): kind = MSO_SHAPE.DIAMOND
    plain = s.fill == "none" and s.line == "none"
    if len(pts) > 5:                                # step-shaped box
        P = [(X(s.x - s.w/2 + a*s.w), Y(s.y - s.h/2 + b*s.h)) for a, b in pts]
        fb = slide.shapes.build_freeform(P[0][0], P[0][1]); fb.add_line_segments(P[1:], close=True); sh = fb.convert_to_shape()
    elif plain: sh = slide.shapes.add_textbox(x, y, w, h)
    else: sh = slide.shapes.add_shape(kind, x, y, w, h)
    st = sh._element.find(qn("p:style"))
    if st is not None: sh._element.remove(st)
    sh.name = s.name or (s.text.replace("\n", " ") if s.text else "Shape")
    if not plain:
        sh.fill.background() if s.fill == "none" else sh.fill.solid()
        if s.fill != "none": sh.fill.fore_color.rgb = rgb(s.fill)
        if s.line == "none": sh.line.fill.background()
        else:
            sh.line.color.rgb = rgb(s.line); sh.line.width = Pt((s.line_pt or 1)*K)
            if s.dash: sh.line.dash_style = MSO_LINE.DASH
    if s.text: _text(sh, s)
    if s.angle: sh.rotation = 270
    return sh

def _conn(slide, c, made):
    r, src, dst, begin, end = c.route, c.src, c.dst, c.begin_arrow, c.end_arrow
    if len(r) == 3 and abs(r[0][0]-r[1][0]) < 1e-6: r, src, dst, begin, end = r[::-1], dst, src, end, begin   # PowerPoint's one-bend connector starts sideways
    a, b = r[0], r[-1]
    kind = MSO_CONNECTOR.STRAIGHT if len(r) == 2 else MSO_CONNECTOR.ELBOW
    cn = slide.shapes.add_connector(kind, X(a[0]), Y(a[1]), X(b[0]), Y(b[1]))
    st = cn._element.find(qn("p:style"))
    if st is not None: cn._element.remove(st)
    for tag, ref in (("a:stCxn", src), ("a:endCxn", dst)):
        if ref and ref[0].id in made and ref[1] in SITE:
            pr = cn._element.find(qn("p:nvCxnSpPr")).find(qn("p:cNvCxnSpPr"))
            e = etree.SubElement(pr, qn(tag)); e.set("id", str(made[ref[0].id].shape_id)); e.set("idx", str(SITE[ref[1]]))
    g = cn._element.spPr.find(qn("a:prstGeom"))
    if len(r) == 3: g.set("prst", "bentConnector2")
    if len(r) == 4:
        av = g.find(qn("a:avLst"))
        if av is None: av = etree.SubElement(g, qn("a:avLst"))
        gd = etree.SubElement(av, qn("a:gd")); gd.set("name", "adj1"); gd.set("fmla", f"val {round(100000*(r[1][0]-a[0])/(b[0]-a[0]))}")
    cn.line.color.rgb = rgb(c.line); cn.line.width = Pt(c.line_pt*K)
    if c.dash: cn.line.dash_style = MSO_LINE.DASH
    ln = cn.line._get_or_add_ln()
    for tag, on in (("a:headEnd", begin), ("a:tailEnd", end)):
        if on:
            e = etree.SubElement(ln, qn(tag)); e.set("type", "triangle"); e.set("w", "med"); e.set("len", "med")
    cn.name = "Connector"

def _table(slide, rows, widths, heights, top):
    # PowerPoint tables need a little more room in the narrow columns; take it from the widest one
    need = [max(w, .7 if w < .62 else 1.0 if w < 1.0 else 1.3 if w == 1.0 else w) for w in widths]
    need[need.index(max(need))] -= sum(need) - sum(widths); widths = [w*.97 for w in need]      # some viewers draw tables slightly wide
    total = sum(widths)
    gf = slide.shapes.add_table(len(rows), len(widths), X(.35), Y(top), L(total), L(sum(heights)))
    t = gf.table; gf.name = "Table"
    pr = t._tbl.tblPr
    for k in ("firstRow", "bandRow"): pr.set(k, "1" if k == "firstRow" else "0")
    sid = pr.find(qn("a:tableStyleId"))
    if sid is not None: sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"       # no built-in style
    for j, w in enumerate(widths): t.columns[j].width = L(w)
    for i, (vals, fills, colors, bold) in enumerate(rows):
        t.rows[i].height = L(heights[i])
        for j, v in enumerate(vals):
            c = t.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = rgb(fills[j]); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = Inches(.05); c.margin_top = c.margin_bottom = Inches(.01)
            tc = c._tc.get_or_add_tcPr()
            for n, tag in enumerate(("a:lnL", "a:lnR", "a:lnT", "a:lnB")):
                e = etree.Element(qn(tag)); e.set("w", "6350"); sf = etree.SubElement(e, qn("a:solidFill"))
                etree.SubElement(sf, qn("a:srgbClr")).set("val", "C8CDD2"); tc.insert(n, e)
            run = c.text_frame.paragraphs[0].add_run(); run.text = v
            run.font.size = Pt(9 if len(rows) > 10 else 10); run.font.bold = bold or (j == 0); run.font.color.rgb = rgb(colors[j])

def export(pages, tables, path, on_top=lambda s: False, title=""):
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    lay = prs.slide_layouts[5]                      # Title Only
    for pg in pages:
        sl = prs.slides.add_slide(lay); shapes = list(pg.shapes)
        t = shapes.pop(0); ti = sl.shapes.title
        ti.left, ti.top, ti.width, ti.height = X(.35), Y(10.82), L(16), L(.48)
        ti.text_frame.word_wrap = True
        for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(ti.text_frame, m, 0)
        ti.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        para = ti.text_frame.paragraphs[0]; para.alignment = PP_ALIGN.LEFT
        run = para.add_run(); run.text = t.text; run.font.size = Pt(22); run.font.bold = True
        if pg.name in tables:
            shapes[0].font_pt = 9/K; _shape(sl, shapes[0]); tb = tables[pg.name]
            _table(sl, tb["rows"], tb["widths"], tb["heights"], tb["top"])
            for s in shapes[1:]:
                if s.name == "Terms": _shape(sl, s)
            continue
        made = {}
        for s in shapes:
            if not on_top(s): made[s.id] = _shape(sl, s)
        for c in pg.conns: _conn(sl, c, made)
        for s in shapes:
            if on_top(s): _shape(sl, s)
    import datetime; cp = prs.core_properties; cp.title = title; cp.comments = ""; cp.created = cp.modified = datetime.datetime.now(); prs.core_properties.author = ""; prs.core_properties.last_modified_by = ""
    for rel in prs.slide_master.part.rels.values():      # Arial: present on both Mac and Windows
        if rel.reltype.endswith("/theme"):
            rel.target_part._blob = rel.target_part.blob.replace(b'latin typeface="Calibri"', b'latin typeface="Arial"')
    prs.save(path)
