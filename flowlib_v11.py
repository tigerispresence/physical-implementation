"""Shared drawing code for the phase plans and the template (Visio + PowerPoint).
v11: handoff option "path": (t0, y, t1) leaves the sender at week t0 (top or bottom), runs at height y, enters the receiver at week t1.
v10: optional Korean copy. Set KO to a dict (English -> Korean) before drawing: titles, subtitles and table pages are translated; timeline pages keep their English chart text."""
import sys, math, os
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/youngkyulee/Downloads/_parser/visio-mcp")
import vsdx_writer as vw
from vsdx_writer import Page, ShapeSpec, ConnSpec, Geom, save
from PIL import ImageFont
from export_pptx_v6 import export
W, H, X0, X1, YTOP, RH, BH = 17.0, 11.0, 2.15, 16.65, 8.86, 0.68, 0.44
TEAMS = [("RTL",0,2,"RTL"),("FE",2,3,"FE"),("DFT",3,4,"DFT"),("BE",4,6,"BE"),("FE",6,7,"FE"),("BE",7,9,"BE"),("Customer",9,10,"Cust.")]
ROWS = [("RTL","Verification"),("RTL","Design"),("FE","Synthesis /\nSDC / LEC"),("DFT","DFT"),("BE","Floorplan"),("BE","Place & Route"),("FE","Timing analysis,\nECO scripts"),("BE","Physical Verif.\n/ Tapeout"),("BE","SDF, sim, IR,\nfix loop"),("Customer","Timing review")]
COL = {"RTL":"#2F6DB5","FE":"#7A4FA3","DFT":"#A8437F","BE":"#2E8B57","Customer":"#5B6472"}
TINT = {"RTL":"#EEF4FB","FE":"#F4EFF9","DFT":"#FAEEF5","BE":"#EEF8F2","Customer":"#F1F2F4"}
HAND, HANDT, INK, GRID, HOT, VHOT, GREY, DARK, YEL = "#D9822B","#A0500A","#222222","#D5D9DE","#E0301E","#9B0F0F","#555555","#3C4754","#FFD400"
PINS = [(0,.5),(1,.5),(.5,1),(.5,0)]
rect = lambda: [Geom().poly([(0,0),(1,0),(1,1),(0,1)])]
_f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 100)
HANGUL = lambda c: "\uac00" <= c <= "\ud7a3" or "\u3130" <= c <= "\u318f"
KW = .95      # Hangul width in em (Malgun Gothic, conservative)
_len = lambda f, t: f.getlength("".join(c for c in t if not HANGUL(c))) + KW*f.size*sum(map(HANGUL, t))
tw = lambda t, pt: max(_len(_f, l) for l in t.split("\n"))/100*pt/72
KO, MISS, RULES = None, [], []      # RULES: (regex, replacement) for strings with numbers
def ko(t):
    if KO is None or not isinstance(t, str) or not t.strip(): return t
    if t in KO: return KO[t]
    if any(map(HANGUL, t)): return t
    import re
    for a, b in RULES:
        if re.fullmatch(a, t): return re.sub(a, b, t)
    if re.search(r"[a-z]{3}", t) and t not in MISS: MISS.append(t)
    return t
pages, TABLES, TRIM = [], {}, set()
SETTLED = set()      # risks drawn green
CRIT = set()      # handoffs numbered on the chart; the rest show only the name
OWN = {}          # task key -> team, where it differs from its lane
team = lambda T, k: OWN.get(k, ROWS[T[k][0]][0])
p = None
def new(name, title, sub):
    global p
    p = Page(name, W, H); pages.append(p); p.tl = False; title, sub = ko(title), ko(sub)
    label(.35, 10.36, 16, .45, title, 24, bold=True, text_align=0, text_margin=(0,0))
    label(.35, 10.1, 16.3, .26, sub, 11.5, text_align=0, text_color="#555555", text_margin=(0,0))
    return p
def box(x, y, w, h, **k):
    if p is not None and not p.tl and "text" in k: k["text"] = ko(k["text"])
    k.setdefault("geoms", rect()); return p.add(ShapeSpec(x=x+w/2, y=y+h/2, w=w, h=h, **k))
def label(x, y, w, h, t, pt=11, **k):
    if not p.tl: t = ko(t)
    return box(x, y, w, h, text=t, font_pt=pt, fill="none", line="none", **k)
def diamond(x, y): box(x-.11, y-.11, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill=INK, line="none", name="Milestone")
def badge(x, y, t): p.add(ShapeSpec(x=x, y=y, w=.4, h=.22, geoms=[Geom().ellipse(.5,.5,.5,.5)], text=t, font_pt=10.5, bold=True, fill=HAND, line="#FFFFFF", text_color="#FFFFFF", text_margin=(0,0), name="Handoff "+t))
def risk(x, y, t): p.add(ShapeSpec(x=x, y=y, w=.4, h=.22, geoms=rect(), text=t, font_pt=11.5, bold=True, fill="#BFE5C8" if t in SETTLED else YEL, line="#111111", line_pt=1.5, text_color="#111111", text_margin=(0,0), name="Risk "+t))
def fit(t, w, top=12.5, low=9.5, h=BH):
    n = t.count("\n")+1; pt = min(top, h*72/(n*1.2))
    while pt > low and tw(t, pt) > w-.05: pt -= .5
    if tw(t, pt) > w-.02: print("TIGHT", p.name, repr(t), round(tw(t,pt),2), round(w,2))
    return pt
def frame(cols, sub, t0, t1, ms, vbar):
    tx = lambda t: X0+(X1-X0)*(t-t0)/(t1-t0); p.tl = True
    for i, (side, name) in enumerate(ROWS):
        y = YTOP-RH*(i+1); box(.75, y, X1-.75, RH, fill=TINT[side], line="#FFFFFF", line_pt=1.5)
        label(.78, y, X0-.8, RH, name, 12, bold=True, text_align=0, text_color=COL[side], text_margin=(.04,0))
    for side, a, b, t in TEAMS:
        h = RH*(b-a); p.add(ShapeSpec(x=.53, y=YTOP-RH*(a+b)/2, w=.4, h=h-.01, text=t, font_pt=10 if len(t) > 4 else 12, bold=True, fill=COL[side], line="none", text_color="#FFFFFF", text_margin=(0,0), geoms=rect(), name="Lane "+side))
    for a, b, t in cols: box(tx(a), 9.8, tx(b)-tx(a), .27, text=t, font_pt=12, bold=True, fill=DARK, line="#FFFFFF", text_color="#FFFFFF", text_margin=(0,0))
    for a, b, t in sub: box(tx(a), 9.55, tx(b)-tx(a), .25, text=t, font_pt=11, fill="#E9ECEF", line="#FFFFFF", text_margin=(0,0))
    for t in vbar: box(tx(t)-.004, YTOP-RH*10, .008, RH*10, fill=GRID, line="none")
    label(.78, 8.95, X0-.83, .4, "Milestones", 12, bold=True, text_align=0, text_margin=(.04,0))
    for i, (t, n) in enumerate(ms):
        diamond(tx(t), 9.4); w = tw(n, 11)+.3; x = tx(t)-w/2; al = 1
        if i == 0: x, al = tx(t)-.12, 0
        elif tx(t)+w/2 > 16.9: x = 16.85-tw(n, 11)-.1; w = tw(n, 11)+.15
        label(x, 8.88, w, .4, n, 11, valign=0, bold=True, text_margin=(0,0), **({"text_align":0} if al == 0 else {}))
    return tx
def legend(note, risks=True, crit=True):
    ly, x = 1.79, .55
    for s in COL: box(x, ly-.09, .3, .18, fill=COL[s], line="none"); label(x+.33, ly-.13, 1.0, .26, s, 11, text_align=0); x += .45+tw(s, 11)+.2
    diamond(x+.1, ly); label(x+.25, ly-.13, 1, .26, "Milestone", 11, text_align=0); x += 1.25
    p.connect(ConnSpec(route=[(x,ly),(x+.4,ly)], line=GREY, line_pt=1, end_arrow=4, straight=True)); label(x+.45, ly-.13, 1.6, .26, "Same team", 11, text_align=0); x += 1.6
    p.connect(ConnSpec(route=[(x,ly),(x+.4,ly)], line=HAND, line_pt=2, end_arrow=4, straight=True)); label(x+.45, ly-.13, 1.4, .26, "Team handoff", 11, text_align=0); x += 1.7
    if crit: badge(x+.21, ly, "H1"); label(x+.45, ly-.13, 1.5, .26, "Critical handoff", 11, text_align=0); x += 1.85
    box(x, ly-.12, .42, .24, fill="#F4A79E", line=VHOT, line_pt=2.5); label(x+.46, ly-.13, 1.6, .26, "Critical loop", 11, text_align=0); x += 1.65
    box(x, ly-.12, .42, .24, fill="#FFFFFF", line="#777777", line_pt=1, dash=True); label(x, ly-.12, .42, .24, "xN", 11, bold=True); label(x+.46, ly-.13, 1.8, .26, "Repeats N times", 11, text_align=0); x += 1.95
    if risks: risk(x+.23, ly, "R1"); label(x+.5, ly-.13, .7, .26, "Risk", 11, text_align=0)
    label(.5, 1.44, 16, .24, note, 11, text_align=0, text_color="#555555")
PT = lambda s, i: (s.x-s.w/2+s.pins[i][0]*s.w, s.y-s.h/2+s.pins[i][1]*s.h)
def pin(s, x, top): s.pins.append(((x-s.x)/s.w+.5, 1 if top else 0)); return len(s.pins)-1
def line(S, a, b, pts, pa, pb, **k):
    p.connect(ConnSpec(route=pts, src=(a,pa), dst=(b,pb), end_arrow=4, **k))
    for (xa,ya),(xb,yb) in zip(pts, pts[1:]):
        for q in S.values():
            if q in (a, b): continue
            if min(xa,xb) < q.x+q.w/2-.01 and max(xa,xb) > q.x-q.w/2+.01 and min(ya,yb) < q.y+q.h/2-.01 and max(ya,yb) > q.y-q.h/2+.01:
                print("THROUGH", p.name, a.name, "->", b.name, "hits", q.name)
def chart(T, links, hand, reps, tx, gap, unit, start=(), drops=(), reject=None, tags=None, first=1, top=12.5):
    """Draws tasks and arrows. Returns the handoff rows: (H, from, to, deliverable, sender, receiver, ready, needed, slack)."""
    S, out, bd = {}, [], []
    for n, a, b, r0, r1, strong, corner in reps:
        x, x2 = tx(a)-.07, tx(b)-gap+min(.05, gap/4+.02); i = .04 if strong else .09; yt, yb = YTOP-RH*r0-i, YTOP-RH*(r1+1)+i
        box(x, yb, x2-x, yt-yb, fill="#F4A79E" if strong else "none", line=VHOT if strong else "#777777", line_pt=3 if strong else 1, dash=not strong, name="Repeats")
        bd.append(((x+x2)/2 if corner == "mid" else x2 if corner in ("top","bottom") else x+.44, YTOP-RH*r0 if corner in ("top","mid") else YTOP-RH*(r1+1), n, strong))
    for k, (r, a, b, t) in T.items():
        x, w = tx(a), tx(b)-tx(a)-(min(gap,.08) if k.startswith("lsdf") else gap)
        S[k] = box(x, YTOP-RH*(r+.5)-BH/2, w, BH, text=t, font_pt=fit(t, w, top), bold=True, fill=COL[team(T,k)], line="none", text_color="#FFFFFF", text_margin=(0,0), pins=list(PINS), name="Task "+t.replace("\n"," "))
    for x, y, n, s in bd: bw = max(.4, tw(f"x{n}",11.5)+.12); p.add(ShapeSpec(x=x-.03-bw/2, y=y, w=bw, h=.22, geoms=rect(), text=f"x{n}", font_pt=11.5, bold=True, fill=VHOT if s else "#666666", line="#FFFFFF", text_color="#FFFFFF", text_margin=(0,0), name="Rounds badge"))
    xe = lambda e: tx(e)-gap/2
    def wire(a, b, o, **k):
        A, B = S[a], S[b]
        x = xe(o.get("e", T[a][2]))
        if o.get("v"):
            if "x" in o: x = tx(o["x"])
            else: x = (max(A.x-A.w/2, B.x-B.w/2)+min(A.x+A.w/2, B.x+B.w/2))/2
            up = B.y > A.y; pa, pb = pin(A, x, up), pin(B, x, not up)
            if o.get("both"): k["begin_arrow"] = 4
            line(S, A, B, [PT(A,pa), PT(B,pb)], pa, pb, **k)
        elif o.get("path"):
            t0, yy, t1 = o["path"]; x, x1 = tx(t0), tx(t1)
            pa, pb = pin(A, x, yy > A.y), pin(B, x1, B.y < yy)
            line(S, A, B, [PT(A,pa), (x,yy), (x1,yy), PT(B,pb)], pa, pb, **k)
        elif o.get("out"):
            pa = pin(A, x, True); line(S, A, B, [PT(A,pa), (x,B.y), PT(B,0)], pa, 0, **k)
        elif o.get("into"):
            pb = pin(B, x, B.y < A.y); line(S, A, B, [PT(A,1), (x,A.y), PT(B,pb)], 1, pb, **k)
        elif abs(A.y-B.y) < 1e-6: line(S, A, B, [PT(A,1), PT(B,0)], 1, 0, **k)
        else: line(S, A, B, [PT(A,1), (x,A.y), (x,B.y), PT(B,0)], 1, 0, **k)
        return x
    for l in links: wire(l[0], l[1], l[2] if len(l) > 2 else {}, line=GREY, line_pt=1.0)
    n = first
    for k, frm, text in start:
        q = S[k]; f"H{n}" in CRIT and badge(q.x-q.w/2+.2, q.y+RH/2, f"H{n}"); out.append((f"H{n}", frm, ROWS[T[k][0]][0], text, "Before start", T[k][3], 0, T[k][1], "start")); n += 1
    for h in hand:
        a, bs, edge, short, full = h[:5]; o = h[5] if len(h) > 5 else {}
        if a not in T: n += 1; continue
        if o.get("hide"):      # listed on the Handoffs page only
            for b in bs: out.append((f"H{n}", team(T,a), team(T,b), full, T[a][3], T[b][3], o["ready"], T[b][1], o.get("kind", "")))
            n += 1; continue
        for b in bs:
            x = wire(a, b, o, line=HAND, line_pt=2.0)
            rd = o.get("ready", o["e"] if o.get("out") else T[a][2])
            out.append((f"H{n}", o.get("from", team(T,a)), team(T,b), full, T[a][3], T[b][3], rd, T[b][1], o.get("kind", "")))
        for b in o.get("also", ()): out.append((f"H{n}", team(T,a), team(T,b), full, T[a][3], T[b][3], o["ready"], T[b][1], o.get("kind", "")))
        y = YTOP-RH*edge; dx, dy = o.get("l", (.24, 0))
        if f"H{n}" in CRIT: badge(x+o.get("bx",0), y, f"H{n}")
        elif abs(dx) == .24: dx /= 4
        w = tw(short, 11)+.06
        label(x+dx if dx > 0 else x+dx-w, y+dy-.1, w+(.15 if dx > 0 else 0), .2, short, 11, text_align=0, text_margin=(.02,0), text_color=HANDT, bold=True); n += 1
    for k, text, to in drops:
        q = S[k]; f"H{n}" in CRIT and badge(q.x+q.w/2-.2, q.y+RH/2, f"H{n}"); out.append((f"H{n}", ROWS[T[k][0]][0], to, text, T[k][3], "Next phase: logic opt", T[k][2], T[k][2], "drop")); n += 1
    if reject:
        a, b, d, lx, lr = reject; A, B = S[a], S[b]; x = tx(d); pa = pin(A, x, True)
        line(S, A, B, [PT(A,pa), (x,B.y), PT(B,1)], pa, 1, line=HOT, line_pt=1.5, dash=True)
        label(tx(lx), YTOP-RH*lr-.1, 1.4, .2, "If rejected", 11, bold=True, text_align=0, text_margin=(.02,0), text_color=VHOT)
    for k, t in (tags or {}).items():
        q = S[k]; t, c = (t+" tr").split()[:2]
        risk(q.x+{"o":-q.w/2-.38,"l":-q.w/2+.25,"c":0,"r":q.w/2-.2}[c[1]], q.y+(RH/2 if c[0] == "t" else -RH/2), t)
    return out
def table(cols, rows, h):
    cols = [(ko(c), w) for c, w in cols]; rows = [([ko(v) for v in r[0]],)+tuple(r[1:]) for r in rows]
    y = 9.62; t = TABLES[p.name] = {"rows": [], "heights": [], "top": y+.38, "widths": [w for _, w in cols]}
    for i, (vals, fills, colors, bold) in enumerate([([c for c, _ in cols], [DARK]*len(cols), ["#FFFFFF"]*len(cols), True)] + rows):
        hh = .38 if i == 0 else h
        if i: y -= h
        t["rows"].append((vals, fills, colors, bold)); t["heights"].append(hh); x = .35
        for v, f, c, (_, w) in zip(vals, fills, colors, cols):
            box(x, y, w, hh, text=v, font_pt=11, bold=bold, fill=f, line="#C8CDD2", line_pt=.75, text_color=c, text_align=0, text_margin=(.06,.04)); x += w
RED, AMB, GRN = "#F5B7B1", "#FCF3CF", "#D5F0DC"
def one(t):
    import re
    if t == "3 h": return "Fill, merge, extract (3 h)"
    t = t.replace("micro-\n", "micro-").replace("-\n", "").replace("patt.", "patterns").replace("Dyn.", "Dynamic").replace("Cover.", "Coverage").replace("FP,", "Floorplan,").replace("\n", " ")
    t = re.sub(r" \(24 h.*?\)| \(go / stop\).*|: .*|; .*", "", t).replace(" layout)", ")")
    return t.split(" all corners")[0].replace("RTL fixes from P&R and simulation", "RTL fixes").replace(" (clock, input, output)", "")
def hand_table(rows, U, h=.34, checks=None):
    """U: unit word, e.g. Day / W."""
    R, m = [], []
    for r in rows:                                     # one row when a handoff reaches two tasks on the same day
        if m and m[-1][0] == r[0] and m[-1][2] == r[2] and m[-1][7] == r[7]: m[-1] = m[-1][:5]+(one(m[-1][5])+" / "+one(r[5]),)+r[6:]
        else: m.append(r)
    rows = m
    for i, r in enumerate(rows):
        hid, a, b, full, sa, sb, rd, nd, kind = r; s = nd-rd
        txt, f = {"start":("Needed first", AMB),"drop":("0, next phase", AMB),"round":("Every round", "#FFFFFF"),"during":("During the task", "#FFFFFF")}.get(kind, (f"{s:g}" if s >= 0 else f"Arrives {-s:g} d in", RED if s < -1e-6 else AMB if s < 1e-6 else GRN))
        if kind == "gate": txt, f = "Go / stop check", "#FFFFFF"
        bg = "#FFFFFF" if i % 2 == 0 else "#F6F7F9"
        R.append(([hid, a, b, full, one(sa), one(sb), f"{U}{rd:g}", f"{U}{nd:g}", txt], ["#F6C58F" if hid in CRIT else bg,TINT.get(a,bg),TINT[b]]+[bg]*5+[f], [INK,COL.get(a,INK),COL[b]]+[INK]*6, False))
    if checks:
        R = [(v[:4]+[checks[v[0]]]+v[4:]+["<TBD>"], f[:4]+[f[3]]+f[4:]+[f[3]], c[:4]+[INK]+c[4:]+[INK], b) for v, f, c, b in R]
        return table([("ID",.65),("From",1.05),("To",1.05),("Deliverable",3.1),("Check before handoff",2.6),("Sending task",2.0),("Receiving task",2.0),("Ready",.8),("Needed",.9),("Slack, weeks",1.25),("Owner",.9)], R, h)
    table([("ID",.7),("From",1.1),("To",1.1),("Deliverable",3.95),("Sending task",2.65),("Receiving task",2.8),("Ready",1.1),("Needed",1.1),("Slack",1.5)], R, h)
def _clean(f):            # no tool name in the file properties
    import zipfile
    z = zipfile.ZipFile(f); d = [(i, z.read(i)) for i in z.namelist()]; z.close()
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
        for i, b in d: z.writestr(i, b.replace(b"<dc:creator>visio-mcp</dc:creator>", b"<dc:creator></dc:creator>") if i == "docProps/core.xml" else b)
def write(order, NAME, title):
    for x in (".vsdx", ".pptx"):
        if os.path.exists(NAME+x): sys.exit(f"{NAME+x} already exists; choose another name")
    pages.sort(key=lambda q: order.index(q.name))
    import check_overlap; check_overlap._w = lambda t, b: _len(check_overlap.FN[bool(b)], t)/200/72; check_overlap.check(pages, TABLES)
    isb = lambda q: q.name.startswith(("Handoff H", "Risk R"))
    export(pages, TABLES, NAME+".pptx", isb, title)
    _sx, _cx = vw._shape_xml, vw._conn_xml
    last = {id(q.conns[-1]): q for q in pages if q.conns}
    plain = {id(b) for q in pages if not q.conns for b in q.shapes}
    vw._shape_xml = lambda q, m: "" if isb(q) and id(q) not in plain else _sx(q, m)
    vw._conn_xml = lambda c: _cx(c)+("".join(_sx(q, {}) for q in last[id(c)].shapes if isb(q)) if id(c) in last else "")
    for q in pages:
        if not q.conns and q.name not in TRIM: continue
        q.height = H-1.1
        for b in q.shapes: b.y -= 1.1
        for c in q.conns: c.route = [(x, y-1.1) for x, y in c.route]
    save(pages, NAME+".vsdx", title); _clean(NAME+".vsdx"); print("saved", NAME, [q.name for q in pages])
