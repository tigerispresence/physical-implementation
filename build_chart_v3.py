"""Builds the flow chart as BOTH Visio (.vsdx) and PowerPoint (.pptx). Edit the tables below, then run:
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python build_chart.py <new file name, no extension>
It never overwrites an existing file. Week numbers and round counts are placeholders."""
import sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/youngkyulee/Downloads/_parser/visio-mcp")
from vsdx_writer import Page, ShapeSpec, ConnSpec, Geom, save
import vsdx_writer as vw
import os
from export_pptx import export
if len(sys.argv) != 2: sys.exit(__doc__)
NAME = sys.argv[1]
for x in (".vsdx", ".pptx"):
    if os.path.exists(NAME + x): sys.exit(f"{NAME + x} already exists; choose another name")
TABLES = {}

WEEKS = 52
TEAMS = [("RTL", 0, 2, "RTL Design"), ("FE", 2, 4, "FE"), ("BE", 4, 8, "BE"), ("Cust", 8, 9, "Customer")]
ROWS = [("RTL", "Verification"), ("RTL", "Design"), ("FE", "Synthesis / SDC"), ("FE", "DFT"),
        ("BE", "Floorplan"), ("BE", "Place & Route"), ("BE", "Timing / Power\nSignoff"), ("BE", "Physical Verif.\n/ Tapeout"), ("Cust", "Timing review")]
# id: (row, start week, end week, label, deliverable)
TASKS = {
 "tb": (0, 6, 10, "Verif. plan\n& testbench", "Verification plan"),
 "sim": (0, 11, 24, "RTL simulation / coverage closure", "Coverage report"),
 "gls": (0, 36, 38.5, "Gate sim\n(zero delay)", "GLS report"),
 "sdf": (0, 43.5, 46, "Gate sim\nwith SDF", "SDF GLS report"),
 "spec": (1, 0, 5, "Spec &\nmicro-architecture", "Design spec"),
 "rtl": (1, 6, 15, "RTL coding", "RTL v0.5"),
 "lint": (1, 16, 19, "Lint / CDC\n/ RDC", "Lint, CDC, RDC reports"),
 "fix": (1, 20, 24, "RTL fix", "RTL v1.0 (freeze)"),
 "feco": (1, 36, 38.5, "Functional\nECO", "RTL ECO patch"),
 "sdc": (2, 8, 12, "SDC draft", "SDC v0.5"),
 "tsyn": (2, 16, 19, "Trial\nsynthesis", "Netlist v0.5"),
 "fsdc": (2, 26, 28.2, "Final\nSDC", "SDC v1.0"),
 "lec": (2, 36, 38.2, "LEC", "LEC report"),
 "eco": (2, 39.2, 41.5, "ECO netlist\n+ LEC", "ECO netlist"),
 "darch": (3, 8, 13, "DFT architecture", "DFT spec"),
 "dins": (3, 20, 24, "DFT IP RTL gen.\n(JTAG / scan IP)", "DFT IP RTL"),
 "stitch": (3, 32.2, 35, "Scan\nstitching", "Scan-stitched netlist, scan DEF"),
 "atpg": (3, 36, 41, "ATPG / patterns", "Test patterns"),
 "dsim": (3, 43.5, 46, "DFT sim\nwith SDF", "Scan / MBIST timing simulation report"),
 "pdk": (4, 6, 13, "PDK / library setup", "BE environment"),
 "tfp": (4, 20, 22, "Trial\nfloorplan", "Floorplan v0.5"),
 "ffp": (4, 32.2, 35, "Floorplan &\npower plan", "Floorplan v1.0"),
 "tpr": (5, 22.8, 25, "Trial P&R", "Timing / congestion report"),
 "lopt": (5, 29.2, 31.3, "Logic\nopt", "Logic-opt netlist"),
 "pnr": (5, 36, 41.6, "Place, CTS, route-opt\n(24 h per run)", "Routed DB, SPEF"),
 "sk": (6, 37, 41.6, "Skew + timing check,\nCTS tuning", "Skew and timing report"),
 "teco": (5, 43.5, 46, "Timing ECO", "Timing-clean ECO database"),
 "sta": (6, 43.5, 46, "STA / SI\nEM / IR", "Signoff timing and power reports"),
 "pv": (7, 43.5, 46, "DRC / LVS\n/ ANT", "Clean PV reports"),
 "cust": (8, 0, 5, "Timing and skew\ntargets", "Timing and skew targets"),
 "cr1": (8, 25.9, 28.2, "Trial\nreview", "Review comments"),
 "cr2": (8, 36, 43, "Review every P&R round", "Review comments"),
 "cr3": (8, 46.8, 49, "Customer\nsignoff", "Timing approval"),
 "gds": (7, 49.6, 51.2, "Final\nGDS", "GDS"),
}
# dependencies inside a team: (from, to, elbow week)
LINKS = [("spec","rtl",None),("spec","tb",5.5),("tb","sim",None),("rtl","lint",None),("lint","fix",None),
 ("sdc","tsyn",None),("darch","dins",None),("stitch","atpg",None),("stitch","lec",35.6),("lopt","ffp",31.75),("atpg","dsim",None),("pdk","tfp",None),
 ("tfp","tpr",22.4),("ffp","pnr",35.6),("sk","sta",None),("pnr","pv",43),("pv","gds",None)]
# handoffs between teams: (from task, [to tasks], elbow week, short label, full deliverable, entry check)
HANDOFFS = [
 ("spec",["sdc","darch"],5.5,"Spec, clocks","Design spec, clock / reset list, DFT requirements","Clock and reset list reviewed"),
 ("spec",["pdk"],5.5,"IP / macro list","IP and memory list, area and I/O estimate","All macros named with sizes"),
 ("cust",["sdc"],5.5,"Timing targets","Timing and skew targets","Skew limit given for every clock"),
 ("rtl",["tsyn"],15.5,"RTL v0.5","RTL v0.5 and file list","Compiles, no black boxes"),
 ("tsyn",["fix"],19.5,"QoR report","Trial synthesis timing / area report","Worst paths listed per block"),
 ("tsyn",["tfp"],19.5,"Netlist + SDC v0.5","Netlist v0.5, SDC v0.5","Links cleanly, all clocks defined"),
 ("tpr",["fsdc"],25.4,"P&R report","Trial P&R timing and congestion report","Covers every critical block"),
 ("tpr",["cr1"],25.4,"Timing report","Trial P&R timing and skew report","All worst paths and clocks included"),
 ("fix",["lopt"],28.75,"RTL v1.0 freeze","RTL v1.0 (frozen), waivers","Lint / CDC clean, coverage goal met"),
 ("dins",["lopt"],28.75,"DFT IP RTL","DFT IP RTL (JTAG, scan IP)","Compiles with the design RTL"),
 ("fsdc",["lopt"],28.75,"SDC v1.0","SDC v1.0, UPF","SDC checks clean"),
 ("cr1",["lopt"],28.75,"Trial OK","Customer comments on trial timing","Comments answered"),
 ("lopt",["stitch"],31.75,"Opt netlist","Logic-opt netlist for scan stitching","No black boxes, DFT IP included"),
 ("stitch",["pnr"],35.6,"Scan netlist","Scan-stitched netlist, scan DEF","Scan rules clean, all chains traced"),
 ("stitch",["gls"],35.6,"Scan netlist","Scan-stitched netlist for gate simulation","LEC pass before results are used"),
 ("sk",["cr2"],39.3,"Reports","Timing and skew report for each P&R round","Same report format every round"),
 ("feco",["eco"],38.85,"RTL ECO patch","RTL patch and list of ECO changes","Re-simulated and approved"),
 ("eco",["teco"],42.05,"ECO netlist","ECO netlist and change list","LEC pass against patched RTL"),
 ("pnr",["sdf"],43,"SDF","Post-route netlist and SDF","All corners, no annotation errors"),
 ("sdf",["gds"],46.4,"Sim signoff","Gate simulation signoff","All tests pass"),
 ("pnr",["dsim"],43,"SDF for DFT","Post-route netlist and SDF for DFT simulation","Shift, capture and MBIST mode corners covered"),
 ("dsim",["gds"],46.4,"DFT signoff","DFT simulation signoff","All scan and MBIST patterns pass"),
 ("sta",["cr3"],46.4,"STA, skew","Signoff timing and skew reports","Zero violations, skew limit met"),
 ("cr3",["gds"],49.25,"Approved","Customer timing approval","Approval in writing"),
]
MILESTONES = [(0,"M0 Kickoff"),(15.5,"M1 RTL v0.5"),(24.9,"M2 RTL freeze"),(35.6,"M3 Scan netlist"),
              (42.5,"M4 Route done"),(46.4,"M5 Signoff"),(51.4,"M6 Tapeout")]
BADGE_EDGE = {3: 8, 8: 8, 9: 2, 10: 5, 12: 8, 16: 7.5, 19: 2, 20: 2, 23: 8, 24: 8}   # shared arrows: show each H number at a different lane line
VIA_TOP = set()     # enters the target from above

# repeating work: (name, xN rounds, tasks, first row, last row, badge corner, next task, teams, what repeats, starts another round, done when)
# xN values are placeholders
REPEATS = [
 ("RTL bug fix", 10, ["sim","lint","fix"], 0, 1, "top", "lopt", "RTL", "Simulate, fix RTL, re-run regression", "Failing test, coverage gap, lint or CDC violation", "Coverage goal met, lint / CDC clean"),
 ("Trial synthesis", 3, ["tsyn"], 2, 2, "bottom", "tfp", "FE, RTL", "Synthesize, adjust RTL / SDC", "Timing miss, SDC change", "Timing good enough for trial P&R"),
 ("Trial P&R", 2, ["tfp","tpr"], 4, 5, "bottom", "fsdc", "BE, FE", "Try floorplan and P&R, report back to FE", "Congestion, macro placement, timing miss", "Floorplan direction agreed"),
 ("Functional ECO", 2, ["gls","feco","eco"], 0, 2, "top", "teco", "RTL, FE, BE", "Patch RTL, update netlist, re-run LEC", "Bug found after RTL freeze", "No open bugs, LEC pass"),
 ("P&R + skew tuning", 8, ["pnr","sk"], 5, 6, "bottom", "teco", "BE, Customer", "Place, CTS, route-opt (24 h), check skew, customer review", "Skew over the limit, setup / hold miss, customer comment", "Skew limit met, few violations left"),
 ("Timing ECO", 5, ["teco","sta"], 5, 6, "top", "gds", "BE, FE", "Fix paths, ECO route, extract, re-run STA", "Setup / hold, transition or SI violation", "Zero violations in every signoff corner"),
 ("DRC / LVS fix", 4, ["pv"], 7, 7, "top", "gds", "BE", "Fix layout, re-run DRC / LVS / ANT", "Any rule violation", "Clean or waived"),
 ("Gate sim with SDF", 2, ["sdf"], 0, 0, "top", "gds", "RTL", "Re-run with updated SDF", "Test failure, or new SDF after an ECO", "All tests pass"),
 ("DFT sim with SDF", 2, ["dsim"], 3, 3, "top", "gds", "FE (DFT)", "Re-run patterns with updated SDF", "Pattern failure, or new SDF after an ECO", "All patterns pass"),
]
W, H = 17.0, 11.0
X0, X1 = 2.15, 16.65
YTOP, RH, BH = 8.35, 0.738, 0.44          # top of lanes, row height, bar height
wx = lambda w: X0 + (X1 - X0) * w / WEEKS
RTL, FE, BE, HAND, FB, INK, GRID = "#2F6DB5", "#7A4FA3", "#2E8B57", "#D9822B", "#C0392B", "#222222", "#D5D9DE"
TINT = {"RTL": "#EEF4FB", "FE": "#F4EFF9", "BE": "#EEF8F2", "Cust": "#F1F2F4"}; COL = {"RTL": RTL, "FE": FE, "BE": BE, "Cust": "#5B6472"}
HOT, WARM, VHOT = "#E0301E", "#F3B0A8", "#9B0F0F"
rect = lambda: [Geom().poly([(0,0),(1,0),(1,1),(0,1)])]
PINS = [(0,.5),(1,.5),(.5,1),(.5,0)]
p = Page("FE-BE Flow", W, H)
def box(x, y, w, h, **k):
    k.setdefault("geoms", rect())
    return p.add(ShapeSpec(x=x+w/2, y=y+h/2, w=w, h=h, **k))
def label(x, y, w, h, t, pt=9, **k):
    return box(x, y, w, h, text=t, font_pt=pt, fill="none", line="none", **k)

label(.35, 10.35, 11, .45, "RTL / FE / BE Implementation Flow", 20, bold=True, text_align=0, text_margin=(0,0))
label(.35, 10.1, 12, .28, "Project: <name>   |   Process: <node>   |   Rev 0.8   |   P&R run = 24 h   |   All weeks are placeholders, counted from kickoff (W0)",
      9, text_align=0, text_color="#666666", text_margin=(0,0))
# lanes
for i, (side, name) in enumerate(ROWS):
    y = YTOP - RH*(i+1)
    box(.75, y, X1-.75, RH, fill=TINT[side], line="#FFFFFF", line_pt=1.5)
    label(.78, y, X0-.83, RH, name, 10, bold=True, text_align=0, text_color=COL[side], text_margin=(.06,0))
for side, a, b, t in TEAMS:
    h = RH*(b-a); cy = YTOP - RH*(a+b)/2
    p.add(ShapeSpec(x=.53, y=cy, w=h-.04, h=.38, angle=math.pi/2, text=t, font_pt=8.5 if side == "Cust" else 13, bold=True, fill=COL[side],
                    line="none", text_color="#FFFFFF", geoms=rect(), name=f"Lane {side}"))
# axis: months (4 weeks) + week numbers
for m in range(0, WEEKS, 4):
    e = min(m+4, WEEKS)
    box(wx(m), 9.65, wx(e)-wx(m), .28, text=f"Month {m//4+1}" if e-m == 4 else "", font_pt=9, bold=True,
        fill="#3C4754", line="#FFFFFF", text_color="#FFFFFF")
    box(wx(m), 9.42, wx(e)-wx(m), .23, text=f"W{m}", font_pt=8, fill="#E9ECEF", line="#FFFFFF", text_align=0, text_margin=(.04,0))
    if m: box(wx(m)-.004, YTOP-RH*9, .008, RH*9, fill=GRID, line="none")
label(.78, 8.5, X0-.83, .7, "Milestones", 10, bold=True, text_align=0, text_margin=(.06,0))
for w, t in MILESTONES:
    box(wx(w)-.11, 8.98, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill="#222222", line="none", name="Milestone", data=[("Week", str(w))])
    label(min(wx(w)-.5, 15.95), 8.5, 1.0, .46, t.replace(" ", "\n", 1), 8, valign=0, text_margin=(0,0), bold=True)
# highlight boxes around repeating work, drawn behind the tasks
BADGES = []
for name, n, ks, r0, r1, corner, *_ in REPEATS:
    a = wx(min(TASKS[k][1] for k in ks))-.07; b = wx(max(TASKS[k][2] for k in ks))+.07
    t, u = YTOP-RH*r0-.1, YTOP-RH*(r1+1)+.1
    g = rect()
    if name == "RTL bug fix":                       # step-shaped, so RTL coding stays outside
        nx = (wx(TASKS["lint"][1])-.07-a)/(b-a)
        g = [Geom().poly([(0,1),(1,1),(1,0),(nx,0),(nx,.5),(0,.5)])]
    top = name == "Timing ECO"
    box(a, u, b-a, t-u, geoms=g, fill="#F2A49B" if top else "#FBE3E0", line=VHOT if top else HOT, line_pt=3 if top else 1.75, dash=not top, name=f"Repeats: {name}",
        data=[("Work", name), ("Rounds (placeholder)", f"x{n}")])
    BADGES.append((b, t if corner == "top" else u, n, top))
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
def wire(a, b, e, **k):
    s, d = S[a], S[b]
    if (a, b) in VIA_TOP:
        return link(s, 1, d, 2, [(d.x, s.y)], **k)
    y0, y1 = s.y, d.y
    link(s, 1, d, 0, [] if e is None or abs(y0-y1) < 1e-6 else [(wx(e),y0),(wx(e),y1)], **k)
for a, b, e in LINKS:
    wire(a, b, e, line="#555555", line_pt=1.0)
for i, (a, bs, e, short, full, chk) in enumerate(HANDOFFS, 1):
    for b in bs:
        if a == "sk":                  # straight down, both ways
            q, c = S["sk"], S["cr2"]; c.pins.append(((q.x-c.x)/c.w+.5, 1))
            p.connect(ConnSpec(route=[pt(q,3),(q.x,c.y+c.h/2)], src=(q,3), dst=(c,4), begin_arrow=4, end_arrow=4, line=HAND, line_pt=2.0)); continue
        wire(a, b, e, line=HAND, line_pt=2.0)
wire("sim", "lopt", 28.75, line=HAND, line_pt=2.0)   # coverage closure is part of the RTL freeze handoff
# loops inside a team
link(S["gls"], 3, S["feco"], 2, line="#555555")
p.connect(ConnSpec(route=[pt(S["sta"],2), pt(S["teco"],3)], src=(S["sta"],2), dst=(S["teco"],3), begin_arrow=4, end_arrow=4, line="#555555"))
for x, y, n, top in BADGES:
    w = .5 if top else .42
    p.add(ShapeSpec(x=x-w/2+.04, y=y, w=w, h=.25 if top else .2, geoms=rect(), text=f"x{n}", font_pt=12 if top else 10, bold=True,
                    fill=VHOT if top else HOT, line="#FFFFFF", line_pt=1, text_color="#FFFFFF", text_margin=(0,0), name="Rounds badge"))
circ = lambda: [Geom().ellipse(.5,.5,.5,.5)]
def badge(x, y, n, page=p):
    page.add(ShapeSpec(x=x, y=y, w=.24, h=.24, geoms=circ(), text=f"H{n}", font_pt=7.5, bold=True, fill=HAND, line="#FFFFFF",
                       text_color="#FFFFFF", text_margin=(0,0), name=f"Handoff H{n}"))
# a badge sits where the arrow crosses the line between two teams
for i, (a, bs, e, short, full, chk) in enumerate(HANDOFFS, 1):
    ra, rb = TASKS[a][0], TASKS[bs[0]][0]
    edge = BADGE_EDGE.get(i, 4 if max(ra, rb) >= 4 else 2)
    y = YTOP - RH*edge
    if a == "sk": e = 39.3
    badge(wx(e), y, i)
    label(wx(e)-.82 if a == "eco" else wx(e)+.14, y-.09, .07*len(short)+.1, .18, short, 8, text_align=0, text_margin=(.02,0), text_color="#A85C10", bold=True)
# legend
ly = .72
for x, c, t in ((2.15,RTL,"RTL task"),(3.3,FE,"FE task"),(4.4,BE,"BE task"),(5.5,"#5B6472","Customer task")):
    box(x, ly-.09, .4, .18, fill=c, line="none"); label(x+.45, ly-.13, 1.1, .26, t, 9, text_align=0)
box(7.0, ly-.11, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill="#222222", line="none"); label(7.25, ly-.13, 1, .26, "Milestone", 9, text_align=0)
for x, c, pw, da, t, w in ((8.2,"#555555",1.0,False,"Same-team dependency",1.7),(10.5,HAND,2.0,False,"Handoff to another team",1.8)):
    p.connect(ConnSpec(route=[(x,ly),(x+.5,ly)], line=c, line_pt=pw, dash=da, end_arrow=4, straight=True)); label(x+.55, ly-.13, w, .26, t, 9, text_align=0)
box(12.85, ly-.12, .6, .24, fill="#FBE3E0", line=HOT, line_pt=1.75, dash=True); label(12.85, ly-.12, .6, .24, "xN", 10, bold=True, text_color=HOT); label(13.5, ly-.13, 3.2, .26, "Repeating work, up to N rounds", 9, text_align=0)
label(2.1, .33, 14, .25, "H numbers match the Handoffs page. Round counts are placeholders and are listed on the Iterations page.", 9, text_align=0, text_color="#666666")

# page 2: handoff list. Slack = receiving task start - sending task end
flow, p = p, Page("Handoffs", W, H)
label(.35, 10.35, 11, .45, "Team Handoffs", 20, bold=True, text_align=0, text_margin=(0,0))
label(.35, 10.1, 15, .28, "Slack = receiving task start minus sending task end. Red: receiver starts before the deliverable is ready. Yellow: under 1 week. Weeks are placeholders.",
      9, text_align=0, text_color="#666666", text_margin=(0,0))
COLS = [("ID",.6),("From",.75),("To",.75),("Deliverable",4.1),("Check before handoff",3.4),("Sending task",1.65),("Receiving task",1.65),("Ready",.75),("Needed",.8),("Slack",.75),("Owner",1.1)]
def row(y, h, vals, fills, colors, bold):
    t = TABLES.setdefault(p.name, {"rows": [], "heights": [], "top": y+h, "widths": [w for _, w in COLS]})
    t["rows"].append((vals, fills, colors, bold)); t["heights"].append(h)
    x = .35
    for (n, w), v, f, c in zip(COLS, vals, fills, colors):
        box(x, y, w, h, text=v, font_pt=9, bold=bold, fill=f, line="#C8CDD2", line_pt=.75, text_color=c, text_align=0, text_margin=(.06,.04)); x += w
row(9.5, .38, [c for c,_ in COLS], ["#3C4754"]*11, ["#FFFFFF"]*11, True)
one = lambda t: t.replace("\n", " ")
bad = 0
for i, (a, bs, e, short, full, chk) in enumerate(HANDOFFS, 1):
    A = (*TASKS[a][:2], TASKS[a][1]+1, *TASKS[a][3:]) if a == "sk" else TASKS[a]; first = min(bs, key=lambda b: TASKS[b][1]); B = TASKS[first]; B = (B[0], A[2], *B[2:]) if a == "sk" else B; sl = B[1]-A[2]
    ta, tb = ROWS[A[0]][0], ROWS[B[0]][0]; bad += sl < 0
    if i == 13:
        hand, p = p, Page("Handoffs 2", W, H)
        label(.35, 10.35, 11, .45, "Team Handoffs (continued)", 20, bold=True, text_align=0, text_margin=(0,0))
        label(.35, 10.1, 15, .28, "Slack = receiving task start minus sending task end. Yellow: under 1 week. Weeks are placeholders.", 9, text_align=0, text_color="#666666", text_margin=(0,0))
        row(9.5, .38, [c for c,_ in COLS], ["#3C4754"]*11, ["#FFFFFF"]*11, True)
    f = "#FFFFFF" if i % 2 else "#F6F7F9"; sf = "#F5B7B1" if sl < 0 else "#FCF3CF" if sl < 1 else "#D5F0DC"
    row(9.5-.52*(i if i < 13 else i-12), .52, [f"H{i}", ta, tb, full, chk, one(A[3]), " + ".join(one(TASKS[b][3]) for b in bs), f"W{A[2]:g}", f"W{B[1]:g}", f"{sl:g} wk", "<TBD>"],
        [f, TINT[ta], TINT[tb]]+[f]*6+[sf, f], [INK, COL[ta], COL[tb]]+[INK]*8, False)
    if sl < 1: print(f"H{i} slack {sl:g}")
# page 3: repeating work
hand2, p = p, Page("Iterations", W, H)
label(.35, 10.35, 11, .45, "Repeating Work", 20, bold=True, text_align=0, text_margin=(0,0))
label(.35, 10.1, 16, .28, "Days per round = working days in the window / rounds (5-day week). Slack after = next task start minus end of this work. Rounds and weeks are placeholders.", 9, text_align=0, text_color="#666666", text_margin=(0,0))
COLS = [("Work",1.75),("Rounds",.75),("Teams",1.2),("What repeats",2.95),("What starts another round",3.25),("Done when",2.75),("Weeks",1.0),("Days per round",1.2),("Slack after",1.45)]
row(9.5, .38, [c for c,_ in COLS], ["#3C4754"]*9, ["#FFFFFF"]*9, True)
for i, (name, n, ks, r0, r1, corner, nxt, teams, what, why, done) in enumerate(REPEATS, 1):
    a, b = min(TASKS[k][1] for k in ks), max(TASKS[k][2] for k in ks); sl = TASKS[nxt][1]-b; top = name == "Timing ECO"
    f = "#FBD9D5" if top else "#FFFFFF"
    row(9.5-.58*i, .58, [name, f"x{n}", teams, what, why, done, f"W{a:g}-W{b:g}", f"{(b-a)*5/n:.1f}", f"{sl:g} wk"],
        [f, VHOT if top else HOT]+[f]*6+["#F5B7B1" if sl < 0 else "#FCF3CF" if sl < 1 else "#D5F0DC"], [INK, "#FFFFFF"]+[INK]*7, False)
    print(name, f"x{n}", f"{(b-a)*5/n:.1f} days/round, slack {sl:g}")
# The writer draws connectors above shapes; move badges above the connectors.
_sx, _cx = vw._shape_xml, vw._conn_xml
is_badge = lambda q: q.name.startswith("Handoff H")
vw._shape_xml = lambda q, m: "" if is_badge(q) else _sx(q, m)
last = flow.conns[-1]
vw._conn_xml = lambda c: _cx(c) + ("".join(_sx(q, {}) for q in flow.shapes if is_badge(q)) if c is last else "")
out = NAME + ".vsdx"
export([flow, hand, hand2, p], TABLES, NAME + ".pptx", is_badge)
save([flow, hand, hand2, p], out, "RTL / FE / BE Implementation Flow")
for a, b, _ in LINKS:
    if TASKS[b][1] < TASKS[a][2]: print("conflict:", a, "->", b)
print("saved", out, "| handoffs with negative slack:", bad)
