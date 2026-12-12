"""Builds RTL_FE_BE_Implementation_Flow_v5.vsdx. Edit the tables below and rerun:
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python build_flow.py
Week numbers are placeholders counted from project kickoff (W0)."""
import sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/youngkyulee/Downloads/_parser/visio-mcp")
from vsdx_writer import Page, ShapeSpec, ConnSpec, Geom, save
import vsdx_writer as vw

WEEKS = 52
TEAMS = [("RTL", 0, 2, "RTL Design"), ("FE", 2, 4, "FE"), ("BE", 4, 8, "BE")]
ROWS = [("RTL", "Verification"), ("RTL", "Design"), ("FE", "Synthesis / SDC"), ("FE", "DFT"),
        ("BE", "Floorplan"), ("BE", "Place & Route"), ("BE", "Timing / Power\nSignoff"), ("BE", "Physical Verif.\n/ Tapeout")]
# id: (row, start week, end week, label, deliverable)
TASKS = {
 "tb": (0, 6, 10, "Verif. plan\n& testbench", "Verification plan"),
 "sim": (0, 11, 24, "RTL simulation / coverage closure", "Coverage report"),
 "gls": (0, 30, 33, "Gate-level sim\n(zero delay)", "GLS report"),
 "sdf": (0, 43.5, 46, "Gate sim\nwith SDF", "SDF GLS report"),
 "spec": (1, 0, 5, "Spec &\nmicro-architecture", "Design spec"),
 "rtl": (1, 6, 15, "RTL coding", "RTL v0.5"),
 "lint": (1, 16, 19, "Lint / CDC\n/ RDC", "Lint, CDC, RDC reports"),
 "fix": (1, 20, 24, "RTL fix", "RTL v1.0 (freeze)"),
 "feco": (1, 30, 33, "Functional\nECO", "RTL ECO patch"),
 "sdc": (2, 8, 12, "SDC draft", "SDC v0.5"),
 "tsyn": (2, 16, 19, "Trial\nsynthesis", "Netlist v0.5"),
 "fsyn": (2, 26, 29, "Final synth.\n+ LEC", "Netlist v1.0, SDC v1.0"),
 "eco": (2, 34, 37, "ECO netlist\n+ LEC", "ECO netlist"),
 "darch": (3, 8, 13, "DFT architecture", "DFT spec"),
 "dins": (3, 20, 24, "Scan / MBIST\ninsertion", "DFT RTL"),
 "atpg": (3, 30, 35, "ATPG / patterns", "Test patterns"),
 "dsim": (3, 43.5, 46, "DFT sim\nwith SDF", "Scan / MBIST timing simulation report"),
 "pdk": (4, 6, 13, "PDK / library setup", "BE environment"),
 "tfp": (4, 20, 22, "Trial\nfloorplan", "Floorplan v0.5"),
 "ffp": (4, 30, 33, "Floorplan &\npower plan", "Floorplan v1.0"),
 "tpr": (5, 22.8, 25, "Trial P&R", "Timing / congestion report"),
 "plc": (5, 34, 36.5, "Placement", "Placed DB"),
 "cts": (5, 37.5, 39.5, "CTS", "CTS DB"),
 "rte": (5, 40, 42.5, "Routing", "Routed DB, SPEF"),
 "teco": (5, 43.5, 46, "Timing ECO", "Timing-clean ECO database"),
 "sta": (6, 43.5, 46, "STA / SI\nEM / IR", "Signoff timing and power reports"),
 "pv": (7, 43.5, 46, "DRC / LVS\n/ ANT", "Clean PV reports"),
 "gds": (7, 47, 49, "Final GDS\nmerge", "GDS"),
}
# dependencies inside a team: (from, to, elbow week)
LINKS = [("spec","rtl",None),("spec","tb",5.5),("tb","sim",None),("rtl","lint",None),("lint","fix",None),
 ("sdc","tsyn",None),("darch","dins",None),("dins","fsyn",24.9),("fsyn","atpg",29.5),("atpg","dsim",None),("pdk","tfp",None),
 ("tfp","tpr",22.4),("ffp","plc",33.5),("plc","cts",None),("cts","rte",None),("rte","sta",43),("rte","pv",43),
 ("sta","gds",46.4),("pv","gds",None)]
# handoffs between teams: (from task, [to tasks], elbow week, short label, full deliverable, entry check)
HANDOFFS = [
 ("spec",["sdc","darch"],5.5,"Spec, clocks","Design spec, clock / reset list, DFT requirements","Clock and reset list reviewed"),
 ("spec",["pdk"],5.5,"IP / macro list","IP and memory list, area and I/O estimate","All macros named with sizes"),
 ("rtl",["tsyn"],15.5,"RTL v0.5","RTL v0.5 and file list","Compiles, no black boxes"),
 ("tsyn",["fix"],19.5,"QoR report","Trial synthesis timing / area report","Worst paths listed per block"),
 ("tsyn",["tfp"],19.5,"Netlist + SDC v0.5","Netlist v0.5, SDC v0.5","Links cleanly, all clocks defined"),
 ("fix",["fsyn"],24.9,"RTL v1.0 freeze","RTL v1.0 (frozen), waivers","Lint / CDC clean, coverage goal met"),
 ("tpr",["fsyn"],25.5,"P&R report","Trial P&R timing and congestion report","Covers every critical block"),
 ("fsyn",["gls"],29.5,"Netlist v1.0","Netlist v1.0 for gate-level simulation","LEC pass against RTL v1.0"),
 ("fsyn",["ffp"],29.5,"Netlist + SDC v1.0","Netlist v1.0, SDC v1.0, scan DEF, UPF","LEC pass, SDC checks clean"),
 ("feco",["eco"],33.5,"RTL ECO patch","RTL patch and list of ECO changes","Re-simulated and approved"),
 ("eco",["cts"],38.5,"ECO netlist","ECO netlist and change list","LEC pass against patched RTL"),
 ("rte",["sdf"],43,"SDF","Post-route netlist and SDF","All corners, no annotation errors"),
 ("sdf",["gds"],46.4,"Sim signoff","Gate simulation signoff","All tests pass"),
 ("rte",["dsim"],43,"SDF for DFT","Post-route netlist and SDF for DFT simulation","Shift, capture and MBIST mode corners covered"),
 ("dsim",["gds"],46.4,"DFT signoff","DFT simulation signoff","All scan and MBIST patterns pass"),
]
MILESTONES = [(0,"M0 Kickoff"),(15.5,"M1 RTL v0.5"),(24.9,"M2 RTL freeze"),(29.5,"M3 Final netlist"),
              (42.75,"M4 Route done"),(46.4,"M5 Signoff"),(49.5,"M6 Tapeout")]
BADGE_EDGE = {12: 2, 13: 2}   # shared arrows: show H12 / H13 at the RTL-FE line, H14 / H15 at the FE-BE line
VIA_TOP = {("eco","cts")}     # enters the target from above

# iteration loops: (name, tasks, frequency, strip line, next task, teams, what repeats, starts another round, done when)
LOOPS = [
 ("RTL bug fix", ["sim","lint","fix"], "High", 0, "fsyn", "RTL", "Simulate, fix RTL, re-run regression", "Failing test, coverage gap, lint or CDC violation", "Coverage goal met, lint / CDC clean"),
 ("Trial synthesis and P&R", ["tsyn","tfp","tpr","fsyn"], "Medium", 1, "ffp", "RTL, FE, BE", "Synthesize, try floorplan, adjust RTL / SDC", "Timing miss, congestion, SDC change", "Timing and congestion good enough to freeze"),
 ("Functional ECO", ["gls","feco","eco"], "Medium", 0, "cts", "RTL, FE, BE", "Patch RTL, update netlist, re-run LEC", "Bug found after RTL freeze", "No open bugs, LEC pass"),
 ("P&R optimization", ["ffp","plc","cts","rte"], "High", 1, "sta", "BE", "Re-place, re-balance clocks, re-route", "Congestion, clock skew, setup / hold miss", "Routed, few enough violations for ECO"),
 ("Signoff closure", ["rte","sta","pv","sdf","dsim"], "High", 0, "gds", "BE, RTL, FE (DFT)", "Fix layout, extract, re-run every signoff check", "STA / SI, EM / IR, DRC / LVS or SDF sim failure", "All signoff checks clean"),
 ("Timing ECO", ["teco","sta"], "Very high", 1, "gds", "BE, FE", "Fix paths, ECO route, extract, re-run STA", "Setup / hold, transition or SI violation", "Zero violations in every signoff corner"),
]
W, H = 17.0, 11.0
X0, X1 = 2.15, 16.65
YTOP, RH, BH = 8.35, 0.83, 0.46          # top of lanes, row height, bar height
wx = lambda w: X0 + (X1 - X0) * w / WEEKS
RTL, FE, BE, HAND, FB, INK, GRID = "#2F6DB5", "#7A4FA3", "#2E8B57", "#D9822B", "#C0392B", "#222222", "#D5D9DE"
TINT = {"RTL": "#EEF4FB", "FE": "#F4EFF9", "BE": "#EEF8F2"}; COL = {"RTL": RTL, "FE": FE, "BE": BE}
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
label(.35, 10.1, 12, .28, "Project: <name>   |   Process: <node>   |   Rev 0.5   |   All weeks are placeholders, counted from kickoff (W0)",
      9, text_align=0, text_color="#666666", text_margin=(0,0))
# lanes
for i, (side, name) in enumerate(ROWS):
    y = YTOP - RH*(i+1)
    box(.75, y, X1-.75, RH, fill=TINT[side], line="#FFFFFF", line_pt=1.5)
    label(.78, y, X0-.83, RH, name, 10, bold=True, text_align=0, text_color=COL[side], text_margin=(.06,0))
for side, a, b, t in TEAMS:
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
    box(wx(w)-.11, 8.98, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill="#222222", line="none", name="Milestone", data=[("Week", str(w))])
    label(wx(w)-.5, 8.5, 1.0, .46, t.replace(" ", "\n", 1), 8, valign=0, text_margin=(0,0), bold=True)
# tasks
S = {}
for k, (r, a, b, t, d) in TASKS.items():
    side = ROWS[r][0]; y = YTOP - RH*(r+.5) - BH/2
    hot = any(k in lp[1] for lp in LOOPS)
    S[k] = box(wx(a), y, wx(b)-wx(a), BH, text=t, font_pt=8, fill=VHOT if k == "teco" else COL[side], line=HOT if hot else "none", line_pt=2.5, text_color="#FFFFFF", bold=True, rounding=.05,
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
        wire(a, b, e, line=HAND, line_pt=2.0)
wire("sim", "fsyn", 24.9, line=HAND, line_pt=2.0)   # coverage closure is part of the RTL freeze handoff
# loops inside a team
link(S["gls"], 3, S["feco"], 2, line=FB, dash=True)
yy = S["rte"].y + BH/2 + .13
link(S["teco"], 2, S["rte"], 2, [(S["teco"].x, yy), (S["rte"].x, yy)], line=FB, dash=True)
link(S["sta"], 2, S["teco"], 3, line=VHOT, line_pt=3, begin_arrow=4)
# iteration tags on task corners, loop arrows, and the hotspot strip
used = {}
for n, lp in enumerate(LOOPS, 1):
    for k in lp[1]:
        q = S[k]; x = q.x - q.w/2 + .13 if k not in used else q.x + q.w/2 - .13
        used[k] = 1
        p.add(ShapeSpec(x=x, y=q.y+BH/2, w=.26, h=.16, geoms=rect(), text=f"L{n}", font_pt=7, bold=True, fill=HOT, line="#FFFFFF",
                        line_pt=.75, text_color="#FFFFFF", text_margin=(0,0), name=f"Loop L{n}"))
    a, b = min(TASKS[k][1] for k in lp[1]), max(TASKS[k][2] for k in lp[1]); hi = lp[2] != "Medium"; hc = {"Medium": WARM, "High": HOT, "Very high": VHOT}[lp[2]]
    box(wx(a), 1.42-.26*lp[3], wx(b)-wx(a), .22, text=f"L{n}  {lp[0]}" if b-a > 4 else "", font_pt=8, bold=True, fill=hc,
        line="none", text_color="#FFFFFF" if hi else "#5A1A12", name=f"Hotspot L{n}")
    if b-a <= 4: label(wx(b)+.05, 1.42-.26*lp[3], 1.2, .22, f"L{n}  {lp[0]}", 8, text_align=0, text_margin=(.02,0), text_color=hc, bold=True)
label(.78, 1.16, X0-.83, .48, "Iteration\nhotspots", 10, bold=True, text_align=0, text_color=HOT, text_margin=(.06,0))
def loop(a, pa, b, pb, route, both=False):
    for q, pin in ((a, pa), (b, pb)):
        if pin not in q.pins: q.pins.append(pin)
    xy = lambda q, pin: (q.x-q.w/2+pin[0]*q.w, q.y-q.h/2+pin[1]*q.h)
    p.connect(ConnSpec(route=[xy(a,pa), *route, xy(b,pb)], src=(a,a.pins.index(pa)), dst=(b,b.pins.index(pb)),
                       end_arrow=4, begin_arrow=4 if both else 0, line=HOT, dash=True))
sm, fx = S["sim"], S["fix"]
loop(sm, ((fx.x-(sm.x-sm.w/2))/sm.w, 0), fx, (.5, 1), [], both=True)
ff, pc, rt = S["ffp"], S["plc"], S["rte"]
yu, yd = pc.y+BH/2+.13, pc.y-BH/2-.1
loop(pc, (.5,1), ff, (.5,0), [(pc.x,yu),(ff.x,yu)])
loop(rt, (.5,0), pc, (.5,0), [(rt.x,yd),(pc.x,yd)])
label(wx(28.75), YTOP-RH*5-.05, .9, .16, "Congestion", 7.5, text_align=0, text_margin=(0,0), text_color=HOT, bold=True)
label(wx(37), yd-.19, 1.1, .16, "Timing / skew fix", 7.5, text_align=0, text_margin=(0,0), text_color=HOT, bold=True)
label(wx(44.95), YTOP-RH*6-.07, .45, .16, "Repeat", 7.5, text_align=0, text_margin=(.02,0), text_color=VHOT, bold=True)
circ = lambda: [Geom().ellipse(.5,.5,.5,.5)]
def badge(x, y, n, page=p):
    page.add(ShapeSpec(x=x, y=y, w=.24, h=.24, geoms=circ(), text=f"H{n}", font_pt=7.5, bold=True, fill=HAND, line="#FFFFFF",
                       text_color="#FFFFFF", text_margin=(0,0), name=f"Handoff H{n}"))
# a badge sits where the arrow crosses the line between two teams
for i, (a, bs, e, short, full, chk) in enumerate(HANDOFFS, 1):
    ra, rb = TASKS[a][0], TASKS[bs[0]][0]
    edge = BADGE_EDGE.get(i, 4 if max(ra, rb) >= 4 else 2)
    y = YTOP - RH*edge
    badge(wx(e), y, i)
    label(wx(e)+.14, y-.09, .07*len(short)+.1, .18, short, 8, text_align=0, text_margin=(.02,0), text_color="#A85C10", bold=True)
# legend
ly = .72
for x, c, t in ((2.15,RTL,"RTL task"),(3.45,FE,"FE task"),(4.7,BE,"BE task")):
    box(x, ly-.09, .4, .18, fill=c, line="none"); label(x+.45, ly-.13, .8, .26, t, 9, text_align=0)
box(6.0, ly-.11, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill="#222222", line="none"); label(6.28, ly-.13, 1, .26, "Milestone", 9, text_align=0)
for x, c, pw, da, t, w in ((7.4,"#555555",1.0,False,"Same-team dependency",1.7),(9.9,HAND,2.0,False,"Handoff to another team",1.8),(12.5,FB,1.0,True,"Feedback / ECO loop",1.6)):
    p.connect(ConnSpec(route=[(x,ly),(x+.5,ly)], line=c, line_pt=pw, dash=da, end_arrow=4, straight=True)); label(x+.55, ly-.13, w, .26, t, 9, text_align=0)
box(14.75, ly-.1, .4, .2, fill="#FFFFFF", line=HOT, line_pt=2.5); label(15.2, ly-.13, 1.6, .26, "Frequent iteration", 9, text_align=0)
label(2.1, .33, 14, .25, "H numbers match the Handoffs page. L numbers match the Iterations page. Hotspot strip: darkest red = very high iteration, red = high, light red = medium.", 9, text_align=0, text_color="#666666")

# page 2: handoff list. Slack = receiving task start - sending task end
flow, p = p, Page("Handoffs", W, H)
label(.35, 10.35, 11, .45, "Team Handoffs", 20, bold=True, text_align=0, text_margin=(0,0))
label(.35, 10.1, 15, .28, "Slack = receiving task start minus sending task end. Red: receiver starts before the deliverable is ready. Yellow: under 1 week. Weeks are placeholders.",
      9, text_align=0, text_color="#666666", text_margin=(0,0))
COLS = [("ID",.6),("From",.75),("To",.75),("Deliverable",4.1),("Check before handoff",3.4),("Sending task",1.65),("Receiving task",1.65),("Ready",.75),("Needed",.8),("Slack",.75),("Owner",1.1)]
def row(y, h, vals, fills, colors, bold):
    x = .35
    for (n, w), v, f, c in zip(COLS, vals, fills, colors):
        box(x, y, w, h, text=v, font_pt=9, bold=bold, fill=f, line="#C8CDD2", line_pt=.75, text_color=c, text_align=0, text_margin=(.06,.04)); x += w
row(9.5, .38, [c for c,_ in COLS], ["#3C4754"]*11, ["#FFFFFF"]*11, True)
one = lambda t: t.replace("\n", " ")
bad = 0
for i, (a, bs, e, short, full, chk) in enumerate(HANDOFFS, 1):
    A = TASKS[a]; first = min(bs, key=lambda b: TASKS[b][1]); B = TASKS[first]; sl = B[1]-A[2]
    ta, tb = ROWS[A[0]][0], ROWS[B[0]][0]; bad += sl < 0
    f = "#FFFFFF" if i % 2 else "#F6F7F9"; sf = "#F5B7B1" if sl < 0 else "#FCF3CF" if sl < 1 else "#D5F0DC"
    row(9.5-.52*i, .52, [f"H{i}", ta, tb, full, chk, one(A[3]), " + ".join(one(TASKS[b][3]) for b in bs), f"W{A[2]:g}", f"W{B[1]:g}", f"{sl:g} wk", "<TBD>"],
        [f, TINT[ta], TINT[tb]]+[f]*6+[sf, f], [INK, COL[ta], COL[tb]]+[INK]*8, False)
    if sl < 1: print(f"H{i} slack {sl:g}")
# page 3: iteration loops
hand, p = p, Page("Iterations", W, H)
label(.35, 10.35, 11, .45, "Iteration Hotspots", 20, bold=True, text_align=0, text_margin=(0,0))
label(.35, 10.1, 15, .28, "Slack after = next task start minus loop end. Frequency is an estimate; confirm with each team. Weeks are placeholders.", 9, text_align=0, text_color="#666666", text_margin=(0,0))
COLS = [("ID",.5),("Loop",1.9),("Frequency",.9),("Teams",1.45),("What repeats",2.95),("What starts another round",3.25),("Done when",2.75),("Weeks",.95),("Slack after",.85),("Rounds planned",.8)]
row(9.5, .38, [c if c != "Rounds planned" else "Rounds" for c,_ in COLS], ["#3C4754"]*10, ["#FFFFFF"]*10, True)
for n, lp in enumerate(LOOPS, 1):
    a, b = min(TASKS[k][1] for k in lp[1]), max(TASKS[k][2] for k in lp[1]); sl = TASKS[lp[4]][1]-b; hi = lp[2] != "Medium"; hc = {"Medium": WARM, "High": HOT, "Very high": VHOT}[lp[2]]
    sf = "#F5B7B1" if sl < 0 else "#FCF3CF" if sl < 1 else "#D5F0DC"
    print(f"L{n} W{a:g}-W{b:g} slack after {sl:g}")
    row(9.5-.62*n, .62, [f"L{n}", lp[0], lp[2], lp[5], lp[6], lp[7], lp[8], f"W{a:g}-W{b:g}", f"{sl:g} wk", "<TBD>"],
        ["#FFFFFF","#FFFFFF",hc]+["#FFFFFF"]*5+[sf,"#FFFFFF"], [INK,INK,"#FFFFFF" if hi else "#5A1A12"]+[INK]*7, False)
# The writer draws connectors above shapes; move badges above the connectors.
_sx, _cx = vw._shape_xml, vw._conn_xml
is_badge = lambda q: q.name.startswith("Handoff H")
vw._shape_xml = lambda q, m: "" if is_badge(q) else _sx(q, m)
last = flow.conns[-1]
vw._conn_xml = lambda c: _cx(c) + ("".join(_sx(q, {}) for q in flow.shapes if is_badge(q)) if c is last else "")
out = "RTL_FE_BE_Implementation_Flow_v5.vsdx"
save([flow, hand, p], out, "RTL / FE / BE Implementation Flow")
for a, b, _ in LINKS:
    if TASKS[b][1] < TASKS[a][2]: print("conflict:", a, "->", b)
print("saved", out, "| handoffs with negative slack:", bad)
