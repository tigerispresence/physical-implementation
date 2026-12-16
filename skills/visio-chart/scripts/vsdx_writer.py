"""Stand-alone Visio (.vsdx) writer: no Visio, no template file, only the Python standard library.

Same API as the visio-mcp `vsdx_writer` the project scripts were written against, so flowlib can use either:
    Page(name, width_in, height_in)      .add(ShapeSpec) -> ShapeSpec   .connect(ConnSpec) -> ConnSpec
    ShapeSpec(x, y, w, h, geoms, text, font_pt, bold, fill, line, line_pt, dash, text_color,
              text_align (0 left, 1 centre), valign (0 top, 1 middle), text_margin (left/right in), pins, name, angle, data)
    ConnSpec(route=[(x, y), ...], src=(shape, pin index), dst=(shape, pin index), line, line_pt, dash,
             begin_arrow, end_arrow, straight)
    Geom().poly([(fx, fy), ...]) / Geom().ellipse(cx, cy, rx, ry)  (fractions of the shape box)
    save(pages, path, title)
Coordinates are inches from the bottom-left corner of the page (Visio convention). x, y of a shape = its centre.
Colours "#RRGGBB" or "none". Module functions _shape_xml(shape, masters) and _conn_xml(conn) may be wrapped by callers
(flowlib does this to draw badges above connectors); save() always calls them through the module.
"""
import math, zipfile, datetime
from xml.sax.saxutils import escape

NS = "http://schemas.microsoft.com/office/visio/2012/main"
RNS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


class Geom:
    def __init__(self):
        self.rows = []          # ("MoveTo"/"LineTo", (fx, fy)) or ("Ellipse", (cx, cy, rx, ry))
    def poly(self, pts, close=True):
        pts = list(pts)
        if close and pts and pts[0] != pts[-1]: pts.append(pts[0])
        self.rows = [("MoveTo", pts[0])] + [("LineTo", p) for p in pts[1:]]
        return self
    def ellipse(self, cx=.5, cy=.5, rx=.5, ry=.5):
        self.rows = [("Ellipse", (cx, cy, rx, ry))]
        return self


class ShapeSpec:
    def __init__(self, x, y, w, h, geoms=None, text=None, font_pt=None, bold=False, fill="#FFFFFF", line="#000000",
                 line_pt=0.75, dash=False, text_color="#000000", text_align=1, valign=1, text_margin=None,
                 pins=None, name="", angle=0, data=None, font="Arial"):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.geoms = geoms if geoms is not None else [Geom().poly([(0, 0), (1, 0), (1, 1), (0, 1)])]
        self.text, self.font_pt, self.bold = text, font_pt, bold
        self.fill, self.line, self.line_pt, self.dash = fill, line, line_pt, dash
        self.text_color, self.text_align, self.valign, self.text_margin = text_color, text_align, valign, text_margin
        self.pins = pins if pins is not None else [(0, .5), (1, .5), (.5, 1), (.5, 0)]    # left, right, top, bottom
        self.name, self.angle, self.data, self.font = name, angle, data or {}, font
        self.id = None


class ConnSpec:
    def __init__(self, route, src=None, dst=None, line="#000000", line_pt=1.0, dash=False, begin_arrow=0, end_arrow=0,
                 straight=False, name=None):
        self.route, self.src, self.dst = [tuple(p) for p in route], src, dst
        self.line, self.line_pt, self.dash = line, line_pt, dash
        self.begin_arrow, self.end_arrow, self.straight, self.name = begin_arrow, end_arrow, straight, name
        self.id = None


class Page:
    _n = 0
    def __init__(self, name, width, height):
        self.name, self.width, self.height = name, width, height
        self.shapes, self.conns = [], []
    def add(self, s):
        Page._n += 1; s.id = Page._n; self.shapes.append(s); return s
    def connect(self, c):
        Page._n += 1; c.id = Page._n; self.conns.append(c); return c


# ---------------------------------------------------------------- XML pieces
f = lambda v: f"{v:.6g}"
def _cell(n, v, u=None, formula=None):
    a = f" U='{u}'" if u else ""
    fo = f" F='{escape(formula)}'" if formula else ""
    return f"<Cell N='{n}' V='{escape(str(v), {chr(39): '&apos;'})}'{a}{fo}/>"
def _line_cells(color, pt, dash):
    if color in (None, "none"): return _cell("LinePattern", 0)
    return _cell("LineColor", color) + _cell("LineWeight", f(pt / 72), "PT") + _cell("LinePattern", 2 if dash else 1)
def _fill_cells(color):
    if color in (None, "none"): return _cell("FillPattern", 0)
    return _cell("FillForegnd", color) + _cell("FillPattern", 1)
def _text_xml(s):
    if not s.text: return ""
    pt = s.font_pt or 9
    l, r = s.text_margin if s.text_margin is not None else (.03, .03)
    out = (_cell("LeftMargin", f(l), "IN") + _cell("RightMargin", f(r), "IN") + _cell("TopMargin", 0, "IN") + _cell("BottomMargin", 0, "IN")
           + _cell("VerticalAlign", 0 if s.valign == 0 else 1))
    out += ("<Section N='Character'><Row IX='0'>" + _cell("Font", s.font) + _cell("Color", s.text_color or "#000000")
            + _cell("Size", f(pt / 72), "PT") + _cell("Style", 1 if s.bold else 0) + "</Row></Section>")
    out += "<Section N='Paragraph'><Row IX='0'>" + _cell("HorzAlign", 0 if s.text_align == 0 else 1) + "</Row></Section>"
    return out
def _geom_xml(s):
    out = []
    for i, g in enumerate(s.geoms):
        rows = []
        for j, (kind, v) in enumerate(g.rows, 1):
            if kind == "Ellipse":
                cx, cy, rx, ry = v
                X, Y = cx * s.w, cy * s.h
                rows.append(f"<Row T='Ellipse' IX='{j}'>" + _cell("X", f(X)) + _cell("Y", f(Y)) + _cell("A", f(X + rx * s.w)) + _cell("B", f(Y))
                            + _cell("C", f(X)) + _cell("D", f(Y + ry * s.h)) + "</Row>")
            else:
                rows.append(f"<Row T='{kind}' IX='{j}'>" + _cell("X", f(v[0] * s.w)) + _cell("Y", f(v[1] * s.h)) + "</Row>")
        nofill = 1 if s.fill in (None, "none") else 0
        nol = 1 if s.line in (None, "none") else 0
        out.append(f"<Section N='Geometry' IX='{i}'>" + _cell("NoFill", nofill) + _cell("NoLine", nol) + _cell("NoShow", 0) + "".join(rows) + "</Section>")
    return "".join(out)
def _props_xml(data):
    if not data: return ""
    rows = "".join(f"<Row N='P{i}'>" + _cell("Label", k) + _cell("Value", v) + _cell("Type", 0) + "</Row>" for i, (k, v) in enumerate(data.items()))
    return f"<Section N='Property'>{rows}</Section>"

def _shape_xml(s, masters=None):
    a = math.radians(s.angle or 0)
    cells = (_cell("PinX", f(s.x), "IN") + _cell("PinY", f(s.y), "IN") + _cell("Width", f(s.w), "IN") + _cell("Height", f(s.h), "IN")
             + _cell("LocPinX", f(s.w / 2), "IN") + _cell("LocPinY", f(s.h / 2), "IN") + _cell("Angle", f(a), "DEG"))
    cells += _line_cells(s.line, s.line_pt or .75, s.dash) + _fill_cells(s.fill)
    cells += _cell("ObjType", 1)
    conn = "<Section N='Connection'>" + "".join(f"<Row IX='{i}'>" + _cell("X", f(px * s.w), "IN") + _cell("Y", f(py * s.h), "IN") + "</Row>"
                                                  for i, (px, py) in enumerate(s.pins)) + "</Section>" if s.pins else ""
    name = escape(s.name or f"Shape{s.id}", {"'": "&apos;"})
    text = f"<Text>{escape(s.text)}</Text>" if s.text else ""
    return f"<Shape ID='{s.id}' NameU='{name}' Name='{name}' Type='Shape'>{cells}{_text_xml(s)}{_geom_xml(s)}{conn}{_props_xml(s.data)}{text}</Shape>"

def _conn_xml(c):
    (bx, by), (ex, ey) = c.route[0], c.route[-1]
    dx, dy = ex - bx, ey - by
    L = math.hypot(dx, dy) or 1e-4
    a = math.atan2(dy, dx); ca, sa = math.cos(-a), math.sin(-a)
    loc = lambda p: ((p[0] - bx) * ca - (p[1] - by) * sa, (p[0] - bx) * sa + (p[1] - by) * ca)   # page -> local (begin at 0,0, end on +x)
    pts = [loc(p) for p in c.route]
    cells = (_cell("PinX", f((bx + ex) / 2), "IN") + _cell("PinY", f((by + ey) / 2), "IN") + _cell("Width", f(L), "IN") + _cell("Height", 0, "IN")
             + _cell("LocPinX", f(L / 2), "IN") + _cell("LocPinY", 0, "IN") + _cell("Angle", f(a), "DEG")
             + _cell("BeginX", f(bx), "IN") + _cell("BeginY", f(by), "IN") + _cell("EndX", f(ex), "IN") + _cell("EndY", f(ey), "IN")
             + _line_cells(c.line, c.line_pt, c.dash) + _cell("BeginArrow", c.begin_arrow or 0) + _cell("EndArrow", c.end_arrow or 0)
             + _cell("BeginArrowSize", 2) + _cell("EndArrowSize", 2) + _cell("ObjType", 2) + _cell("ShapeRouteStyle", 16 if not c.straight else 2)
             + _cell("ConLineRouteExt", 1) + _cell("NoAlignBox", 1))
    rows = "".join(f"<Row T='{'MoveTo' if i == 0 else 'LineTo'}' IX='{i+1}'>" + _cell("X", f(x)) + _cell("Y", f(y)) + "</Row>" for i, (x, y) in enumerate(pts))
    geom = "<Section N='Geometry' IX='0'>" + _cell("NoFill", 1) + _cell("NoLine", 0) + _cell("NoShow", 0) + rows + "</Section>"
    name = escape(c.name or "Dynamic connector", {"'": "&apos;"})
    return f"<Shape ID='{c.id}' NameU='{name}' Name='{name}' Type='Shape'>{cells}{geom}</Shape>"

def _connects_xml(pg):
    out = []
    for c in pg.conns:
        for end, ref, cellname in (("Begin", c.src, "BeginX"), ("End", c.dst, "EndX")):
            if not ref: continue
            s, i = ref
            out.append(f"<Connect FromSheet='{c.id}' FromCell='{cellname}' FromPart='{9 if end == 'Begin' else 12}' ToSheet='{s.id}' ToCell='Connections.X{i+1}' ToPart='{100+i}'/>")
    return f"<Connects>{''.join(out)}</Connects>" if out else ""

def _page_xml(pg):
    import sys
    me = sys.modules[__name__]            # look the writers up at call time so callers can wrap them
    body = "".join(me._shape_xml(s, {}) for s in pg.shapes) + "".join(me._conn_xml(c) for c in pg.conns)
    return (f"<?xml version='1.0' encoding='utf-8' ?><PageContents xmlns='{NS}' xmlns:r='{RNS}' xml:space='preserve'>"
            f"<Shapes>{body}</Shapes>{_connects_xml(pg)}</PageContents>")

def save(pages, path, title=""):
    now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    ct = ("<?xml version='1.0' encoding='utf-8' standalone='yes'?><Types xmlns='http://schemas.openxmlformats.org/package/2006/content-types'>"
          "<Default Extension='rels' ContentType='application/vnd.openxmlformats-package.relationships+xml'/>"
          "<Default Extension='xml' ContentType='application/xml'/>"
          "<Override PartName='/visio/document.xml' ContentType='application/vnd.ms-visio.drawing.main+xml'/>"
          "<Override PartName='/visio/pages/pages.xml' ContentType='application/vnd.ms-visio.pages+xml'/>"
          + "".join(f"<Override PartName='/visio/pages/page{i}.xml' ContentType='application/vnd.ms-visio.page+xml'/>" for i in range(1, len(pages) + 1))
          + "<Override PartName='/visio/windows.xml' ContentType='application/vnd.ms-visio.windows+xml'/>"
          "<Override PartName='/docProps/core.xml' ContentType='application/vnd.openxmlformats-package.core-properties+xml'/>"
          "<Override PartName='/docProps/app.xml' ContentType='application/vnd.openxmlformats-officedocument.extended-properties+xml'/></Types>")
    rels = ("<?xml version='1.0' encoding='utf-8' standalone='yes'?><Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>"
            "<Relationship Id='rId1' Type='http://schemas.microsoft.com/visio/2010/relationships/document' Target='visio/document.xml'/>"
            "<Relationship Id='rId2' Type='http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties' Target='docProps/core.xml'/>"
            "<Relationship Id='rId3' Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties' Target='docProps/app.xml'/></Relationships>")
    core = ("<?xml version='1.0' encoding='utf-8' standalone='yes'?><cp:coreProperties xmlns:cp='http://schemas.openxmlformats.org/package/2006/metadata/core-properties' "
            "xmlns:dc='http://purl.org/dc/elements/1.1/' xmlns:dcterms='http://purl.org/dc/terms/' xmlns:xsi='http://www.w3.org/2001/XMLSchema-instance'>"
            f"<dc:title>{escape(title)}</dc:title><dc:creator></dc:creator>"
            f"<dcterms:created xsi:type='dcterms:W3CDTF'>{now}</dcterms:created><dcterms:modified xsi:type='dcterms:W3CDTF'>{now}</dcterms:modified></cp:coreProperties>")
    app = ("<?xml version='1.0' encoding='utf-8' standalone='yes'?><Properties xmlns='http://schemas.openxmlformats.org/officeDocument/2006/extended-properties'>"
           "<Application>Microsoft Visio</Application><DocSecurity>0</DocSecurity></Properties>")
    doc = (f"<?xml version='1.0' encoding='utf-8' ?><VisioDocument xmlns='{NS}' xmlns:r='{RNS}' xml:space='preserve'>"
           "<DocumentSettings TopPage='0' DefaultTextStyle='0' DefaultLineStyle='0' DefaultFillStyle='0' DefaultGuideStyle='0'/>"
           "<Colors/><FaceNames><FaceName NameU='Arial' Name='Arial'/></FaceNames>"
           "<StyleSheets><StyleSheet ID='0' NameU='No Style' Name='No Style'>"
           + _cell("LineWeight", f(.75 / 72), "PT") + _cell("LineColor", "#000000") + _cell("LinePattern", 1)
           + _cell("FillForegnd", "#FFFFFF") + _cell("FillPattern", 1) + _cell("EndArrowSize", 2) + _cell("BeginArrowSize", 2)
           + "<Section N='Character'><Row IX='0'>" + _cell("Font", "Arial") + _cell("Color", "#000000") + _cell("Size", f(9 / 72), "PT") + "</Row></Section>"
           "</StyleSheet></StyleSheets></VisioDocument>")
    docrels = ("<?xml version='1.0' encoding='utf-8' standalone='yes'?><Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>"
               "<Relationship Id='rId1' Type='http://schemas.microsoft.com/visio/2010/relationships/pages' Target='pages/pages.xml'/>"
               "<Relationship Id='rId2' Type='http://schemas.microsoft.com/visio/2010/relationships/windows' Target='windows.xml'/></Relationships>")
    pagesx = (f"<?xml version='1.0' encoding='utf-8' ?><Pages xmlns='{NS}' xmlns:r='{RNS}' xml:space='preserve'>"
              + "".join(f"<Page ID='{i-1}' NameU='{escape(p.name, {chr(39): '&apos;'})}' Name='{escape(p.name, {chr(39): '&apos;'})}'><PageSheet>"
                        + _cell("PageWidth", f(p.width), "IN") + _cell("PageHeight", f(p.height), "IN") + _cell("DrawingScale", 1, "IN") + _cell("PageScale", 1, "IN")
                        + _cell("DrawingSizeType", 0) + _cell("PrintPageOrientation", 2)
                        + f"</PageSheet><Rel r:id='rId{i}'/></Page>" for i, p in enumerate(pages, 1)) + "</Pages>")
    pagesrels = ("<?xml version='1.0' encoding='utf-8' standalone='yes'?><Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>"
                 + "".join(f"<Relationship Id='rId{i}' Type='http://schemas.microsoft.com/visio/2010/relationships/page' Target='page{i}.xml'/>" for i in range(1, len(pages) + 1))
                 + "</Relationships>")
    windows = (f"<?xml version='1.0' encoding='utf-8' ?><Windows xmlns='{NS}' xmlns:r='{RNS}' xml:space='preserve' ClientWidth='1600' ClientHeight='900'>"
               "<Window ID='0' WindowType='Drawing' WindowState='1073741824' ViewScale='-1' ViewCenterX='0' ViewCenterY='0' Page='0'/></Windows>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels)
        z.writestr("docProps/core.xml", core); z.writestr("docProps/app.xml", app)
        z.writestr("visio/document.xml", doc); z.writestr("visio/_rels/document.xml.rels", docrels)
        z.writestr("visio/pages/pages.xml", pagesx); z.writestr("visio/pages/_rels/pages.xml.rels", pagesrels)
        z.writestr("visio/windows.xml", windows)
        for i, p in enumerate(pages, 1): z.writestr(f"visio/pages/page{i}.xml", _page_xml(p))
    return path
