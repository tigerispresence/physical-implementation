"""Builds FE_BE_Implementation_Flow.vsdx. Edit the tables below and rerun:
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python build_flow.py
Week numbers are placeholders counted from project kickoff (W0)."""
import sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/youngkyulee/Downloads/_parser/visio-mcp")
from vsdx_writer import Page, ShapeSpec, ConnSpec, Geom, save

WEEKS = 50
ROWS = [("FE", "Verification"), ("FE", "RTL Design"), ("FE", "Synthesis / SDC"), ("FE", "DFT"),
        ("BE", "Floorplan"), ("BE", "Place & Route"), ("BE", "Timing / Power\nSignoff"), ("BE", "Physical Verif.\n/ Tapeout")]
# id: (row, start week, end week, label, deliverable)
TASKS = {
 "tb": (0, 6, 10, "Verif. plan\n& testbench", "Verification plan"),
 "sim": (0, 11, 23, "RTL simulation / coverage closure", "Coverage report"),
 "gls": (0, 29, 34, "Gate-level sim\n(zero delay)", "GLS report"),
 "sdf": (0, 43, 45.5, "Gate sim\nwith SDF", "SDF GLS report"),
 "spec": (1, 0, 5, "Spec &\nmicro-architecture", "Design spec"),
 "rtl": (1, 6, 15, "RTL coding", "RTL v0.5"),
 "lint": (1, 16, 19, "Lint / CDC\n/ RDC", "Lint, CDC, RDC reports"),
 "fix": (1, 20, 23, "RTL fix", "RTL v1.0 (freeze)"),
 "feco": (1, 29, 34, "Functional ECO", "ECO netlist"),
 "sdc": (2, 8, 12, "SDC draft", "SDC v0.5"),
 "tsyn": (2, 16, 19, "Trial\nsynthesis", "Netlist v0.5"),
 "fsyn": (2, 24, 28, "Final synthesis\n+ LEC", "Netlist v1.0, SDC v1.0"),
 "darch": (3, 8, 13, "DFT architecture", "DFT spec"),
 "dins": (3, 20, 23, "Scan / MBIST\ninsertion", "DFT RTL"),
 "atpg": (3, 29, 34, "ATPG / patterns", "Test patterns"),
 "pdk": (4, 6, 13, "PDK / library setup", "BE environment"),
 "tfp": (4, 20, 23, "Trial\nfloorplan", "Floorplan v0.5"),
 "ffp": (4, 29, 32, "Floorplan &\npower plan", "Floorplan v1.0"),
 "tpr": (5, 24, 28, "Trial P&R", "Timing / congestion report"),
 "plc": (5, 33, 36, "Placement", "Placed DB"),
 "cts": (5, 36.5, 38.5, "CTS", "CTS DB"),
 "rte": (5, 39, 41.5, "Routing", "Routed DB, SPEF"),
 "sta": (6, 42.5, 45, "STA / SI\nEM / IR", "Signoff timing and power reports"),
 "pv": (7, 42.5, 45, "DRC / LVS\n/ ANT", "Clean PV reports"),
 "gds": (7, 46.2, 48.5, "Final GDS\nmerge", "GDS"),
}
# (from, to, elbow week, kind[, label])   kind: flow | handoff
LINKS = [("spec","rtl",None,"flow"),("spec","tb",5.5,"flow"),("spec","sdc",5.5,"flow"),("spec","darch",5.5,"flow"),
 ("tb","sim",None,"flow"),("rtl","lint",None,"flow"),("rtl","tsyn",15.5,"flow"),("sdc","tsyn",None,"flow"),
 ("lint","fix",None,"flow"),("sim","fsyn",23.5,"flow"),("darch","dins",None,"flow"),("fix","fsyn",23.5,"flow"),("dins","fsyn",23.5,"flow"),
 ("tsyn","tfp",19.5,"handoff"),("pdk","tfp",None,"flow"),("tfp","tpr",23.5,"flow"),
 ("fsyn","gls",28.5,"flow"),("fsyn","atpg",28.5,"flow"),("fsyn","ffp",28.5,"handoff"),("ffp","plc",32.5,"flow"),
 ("plc","cts",None,"flow"),("cts","rte",None,"flow"),("rte","sta",42,"flow"),("rte","pv",42,"flow"),
 ("rte","sdf",42,"handoff"),("sta","gds",45.75,"flow"),("pv","gds",45.75,"flow"),("sdf","gds",45.75,"flow")]
MILESTONES = [(0,"M0 Kickoff"),(15.5,"M1 RTL v0.5"),(23.5,"M2 RTL freeze"),(28.5,"M3 Final netlist"),
              (41.75,"M4 Route done"),(45.4,"M5 Signoff"),(49,"M6 Tapeout")]

W, H = 17.0, 11.0
X0, X1 = 2.15, 16.65
YTOP, RH, BH = 8.35, 0.83, 0.46          # top of lanes, row height, bar height
wx = lambda w: X0 + (X1 - X0) * w / WEEKS
FE, BE, HAND, FB, INK, GRID = "#2F6DB5", "#2E8B57", "#D9822B", "#C0392B", "#222222", "#D5D9DE"
TINT = {"FE": "#EEF4FB", "BE": "#EEF8F2"}; COL = {"FE": FE, "BE": BE}
rect = lambda: [Geom().poly([(0,0),(1,0),(1,1),(0,1)])]
PINS = [(0,.5),(1,.5),(.5,1),(.5,0)]
p = Page("FE-BE Flow", W, H)
def box(x, y, w, h, **k):
    k.setdefault("geoms", rect())
    return p.add(ShapeSpec(x=x+w/2, y=y+h/2, w=w, h=h, **k))
def label(x, y, w, h, t, pt=9, **k):
    return box(x, y, w, h, text=t, font_pt=pt, fill="none", line="none", **k)

label(.35, 10.35, 11, .45, "FE / BE Implementation Flow", 20, bold=True, text_align=0, text_margin=(0,0))
label(.35, 10.1, 12, .28, "Project: <name>   |   Process: <node>   |   Rev 0.1   |   All weeks are placeholders, counted from kickoff (W0)",
      9, text_align=0, text_color="#666666", text_margin=(0,0))
# lanes
for i, (side, name) in enumerate(ROWS):
    y = YTOP - RH*(i+1)
    box(.75, y, X1-.75, RH, fill=TINT[side], line="#FFFFFF", line_pt=1.5)
    label(.78, y, X0-.83, RH, name, 10, bold=True, text_align=0, text_color=COL[side], text_margin=(.06,0))
for side, a, b, t in (("FE",0,4,"FE  (Front-End)"),("BE",4,8,"BE  (Back-End)")):
    h = RH*(b-a); cy = YTOP - RH*(a+b)/2
    p.add(ShapeSpec(x=.53, y=cy, w=h-.04, h=.38, angle=math.pi/2, text=t, font_pt=13, bold=True, fill=COL[side],
                    line="none", text_color="#FFFFFF", geoms=rect(), name=f"Lane {side}"))
# axis: months (4 weeks) + week numbers
for m in range(0, WEEKS, 4):
    e = min(m+4, WEEKS)
    box(wx(m), 9.65, wx(e)-wx(m), .28, text=f"Month {m//4+1}" if e-m == 4 else "", font_pt=9, bold=True,
        fill="#3C4754", line="#FFFFFF", text_color="#FFFFFF")
    box(wx(m), 9.42, wx(e)-wx(m), .23, text=f"W{m}", font_pt=8, fill="#E9ECEF", line="#FFFFFF", text_align=0, text_margin=(.04,0))
    if m: box(wx(m)-.004, YTOP-RH*8, .008, RH*8, fill=GRID, line="none")
label(.78, 8.5, X0-.83, .7, "Milestones", 10, bold=True, text_align=0, text_margin=(.06,0))
for w, t in MILESTONES:
    box(wx(w)-.11, 8.98, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill="#8E44AD", line="none", name="Milestone", data=[("Week", str(w))])
    label(wx(w)-.5, 8.5, 1.0, .46, t.replace(" ", "\n", 1), 8, valign=0, text_margin=(0,0), bold=True)
# tasks
S = {}
for k, (r, a, b, t, d) in TASKS.items():
    side = ROWS[r][0]; y = YTOP - RH*(r+.5) - BH/2
    S[k] = box(wx(a), y, wx(b)-wx(a), BH, text=t, font_pt=8, fill=COL[side], line="none", text_color="#FFFFFF", bold=True, rounding=.05,
               pins=list(PINS), text_margin=(.02,.02), name=f"Task {k}",
               data=[("Owner","<TBD>"),("Start week",f"W{a:g}"),("End week",f"W{b:g}"),("Deliverable",d),("Status","Not started")])
def pt(s, pin): return (s.x - s.w/2 + PINS[pin][0]*s.w, s.y - s.h/2 + PINS[pin][1]*s.h)
def link(a, pa, b, pb, mid=(), **k):
    p.connect(ConnSpec(route=[pt(a,pa), *mid, pt(b,pb)], src=(a,pa), dst=(b,pb), end_arrow=4, **k))
for a, b, e, kind in LINKS:
    s, d = S[a], S[b]; y0, y1 = pt(s,1)[1], pt(d,0)[1]
    mid = [] if e is None or abs(y0-y1) < 1e-6 else [(wx(e),y0),(wx(e),y1)]
    link(s, 1, d, 0, mid, line=HAND if kind == "handoff" else "#555555", line_pt=2.0 if kind == "handoff" else 1.0)
# feedback / ECO loops
link(S["tpr"], 2, S["fsyn"], 3, line=FB, dash=True)
link(S["gls"], 3, S["feco"], 2, line=FB, dash=True)
fe, pl = S["feco"], S["plc"]
link(fe, 1, pl, 2, [(pt(pl,2)[0], fe.y)], line=HAND, line_pt=2.0)
yy = S["rte"].y + BH/2 + .13
link(S["sta"], 2, S["rte"], 2, [(S["sta"].x, yy), (S["rte"].x, yy)], line=FB, dash=True)
for x, r, dy, w, t, c in ((19.6,3,.02,1.2,"Trial netlist + SDC",HAND),(28.65,3,.02,1.1,"Netlist v1.0 + SDC",HAND),
                  (34.6,2,.02,.9,"ECO netlist",HAND),(42.1,2,.02,.7,"SDF",HAND),
                  (26.1,4,.02,.85,"P&R feedback",FB),(43.85,5,.12,.8,"ECO loop",FB)):
    label(wx(x), YTOP-RH*(r+1)+dy, w, .16, t, 7.5, text_align=0, text_margin=(.02,0), text_color=c, bold=True)
# legend
ly = 1.02
for x, c, t in ((2.15,FE,"FE task"),(3.6,BE,"BE task")):
    box(x, ly-.09, .4, .18, fill=c, line="none"); label(x+.45, ly-.13, .9, .26, t, 9, text_align=0)
box(5.05, ly-.11, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill="#8E44AD", line="none"); label(5.35, ly-.13, 1, .26, "Milestone", 9, text_align=0)
for x, c, pw, da, t, w in ((6.6,"#555555",1.0,False,"Dependency",1.1),(8.4,HAND,2.0,False,"FE / BE handoff",1.4),(10.5,FB,1.0,True,"Feedback / ECO loop",1.6)):
    p.connect(ConnSpec(route=[(x,ly),(x+.5,ly)], line=c, line_pt=pw, dash=da, end_arrow=4, straight=True)); label(x+.55, ly-.13, w, .26, t, 9, text_align=0)
save([p], "FE_BE_Implementation_Flow.vsdx", "FE / BE Implementation Flow")
