"""Three design phases (Initial / Stable / Final), 3 weeks each -> Visio + PowerPoint. Edit the tables, then run:
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python build_3phase.py <new file name, no extension>
Never overwrites. Times are working days from the start of the phase (day 3 = end of the 3rd working day)."""
import sys, math, os
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/youngkyulee/Downloads/_parser/visio-mcp")
import vsdx_writer as vw
from vsdx_writer import Page, ShapeSpec, ConnSpec, Geom, save
from export_pptx import export
if len(sys.argv) != 2: sys.exit(__doc__)
NAME = sys.argv[1]
for x in (".vsdx", ".pptx"):
    if os.path.exists(NAME + x): sys.exit(f"{NAME + x} already exists; choose another name")

DAYS = 15
TEAMS = [("RTL", 0, 2, "RTL Design"), ("FE", 2, 4, "FE"), ("BE", 4, 8, "BE")]
ROWS = [("RTL", "Verification"), ("RTL", "Design"), ("FE", "Synthesis / SDC"), ("FE", "DFT"),
        ("BE", "Floorplan"), ("BE", "Place & Route"), ("BE", "Timing / Power\nSignoff"), ("BE", "Physical Verif.\n/ Tapeout")]
# tasks: id: (row, start day, end day, label)
# links: (from, to)   handoffs: (from, [to], team line 2=RTL/FE 4=FE/BE, short label, full deliverable)
# repeats: (rounds, [tasks], first row, last row)
PHASES = [
 dict(name="Initial", verdict="Fits only with reduced scope", vcol="#B98A00", goal="Prove the floorplan, timing and flow with one complete run",
  tasks={"syn":(2,0,3,"Synthesis + scan\n+ LEC"),"ffp":(4,0,3,"Floorplan + power plan\n(starts before netlist)"),"gls":(0,3,6,"Gate-level sim\n(zero delay)"),
   "reg":(0,6,13,"RTL regression for Stable"),"rtl1":(1,3,9,"RTL fixes for Stable (known bugs)"),"rtl2":(1,9,13,"RTL fixes from\nP&R feedback"),
   "drop":(1,13,15,"Release\nRTL v0.9"),"sdc":(2,9,13,"SDC cleanup"),"atpg":(3,3,7,"ATPG dry run"),"plc":(5,3,5.5,"Placement"),"cts":(5,5.5,7,"CTS"),
   "rte":(5,7,9,"Routing"),"teco":(5,9,13,"Timing ECO (biggest problems only)"),"sta":(6,9,13,"Extract + STA / SI, IR check"),
   "pv":(7,9,13,"DRC / LVS (report only)"),"rev":(6,13,15,"Phase review")},
  links=[("ffp","plc"),("syn","atpg"),("plc","cts"),("cts","rte"),("rte","sta"),("rte","pv"),("gls","reg"),("rtl1","rtl2"),("rtl2","drop"),("reg","drop"),("sta","rev"),("pv","rev")],
  hand=[("syn",["plc"],4,"Netlist + SDC v0.5","Netlist v0.5, SDC v0.5"),("syn",["gls"],2,"Netlist v0.5","Netlist v0.5 for gate-level simulation"),
   ("rte",["sdc"],4,"Timing report","Post-route timing report"),("rte",["rtl2"],2,"Timing + congestion","Post-route timing and congestion report")],
  drop=("drop","RTL v0.9 for the Stable phase"), rep=[(2,["ffp"],4,4),(2,["teco","sta"],5,6)],
  ms=[(0,"RTL v0.5 in"),(3,"Netlist v0.5"),(9,"Route done"),(15,"Initial done")]),
 dict(name="Stable", verdict="Very tight", vcol="#D9822B", goal="Get nearly clean, and lock the floorplan, SDC and RTL for Final",
  tasks={"syn":(2,0,2,"Synthesis + scan\n+ LEC"),"ffp":(4,0,2,"Floorplan update"),"gls":(0,2,5,"Gate-level sim\n(zero delay)"),"rtl1":(1,2,7.5,"Critical RTL fixes only"),
   "rtl2":(1,7.5,12.5,"Last RTL fixes from P&R and simulation"),"drop":(1,12.5,15,"Freeze + release\nRTL v1.0"),"sdc":(2,7.5,12.5,"Final SDC"),"atpg":(3,2,6,"ATPG patterns"),
   "plc":(5,2,4,"Placement"),"cts":(5,4,5.5,"CTS"),"rte":(5,5.5,7.5,"Routing"),"teco":(5,7.5,12.5,"Timing ECO"),"sta":(6,7.5,12.5,"Extract + STA / SI, EM / IR"),
   "pv":(7,7.5,12.5,"DRC / LVS / ANT"),"sdf":(0,8.5,12.5,"Gate sim with SDF (first pass)"),"dsim":(3,8.5,12.5,"DFT sim with SDF (first pass)"),"rev":(6,12.5,15,"Phase review,\nlock floorplan")},
  links=[("ffp","plc"),("syn","atpg"),("plc","cts"),("cts","rte"),("rte","sta"),("rte","pv"),("rtl1","rtl2"),("rtl2","drop"),("sdf","drop"),("sta","rev"),("pv","rev")],
  hand=[("syn",["plc"],4,"Netlist + SDC v0.9","Netlist v0.9, SDC v0.9, scan DEF"),("syn",["gls"],2,"Netlist v0.9","Netlist v0.9 for gate-level simulation"),
   ("rte",["sdc","dsim"],4,"Timing + SDF","Timing report, post-route netlist and SDF"),("rte",["rtl2","sdf"],2,"Timing + SDF","Timing report, post-route netlist and SDF"),
   ("dsim",["rev"],4,"DFT results","DFT simulation results")],
  drop=("drop","RTL v1.0 (frozen) for the Final phase"), rep=[(3,["teco","sta"],5,6),(3,["pv"],7,7),(2,["sdf"],0,0),(2,["dsim"],3,3)],
  ms=[(0,"RTL v0.9 in"),(2,"Netlist v0.9"),(7.5,"Route done"),(15,"Stable done")]),
 dict(name="Final", verdict="High risk: half a day of buffer", vcol="#9B0F0F", goal="Signoff-clean tapeout",
  tasks={"syn":(2,0,1.5,"Synthesis\n+ LEC"),"ffp":(4,0,1.5,"Load locked\nfloorplan"),"gls":(0,1.5,4,"Gate-level sim\n(zero delay)"),"atpg":(3,1.5,5,"Final ATPG patterns"),
   "plc":(5,1.5,3,"Placement"),"cts":(5,3,4,"CTS"),"rte":(5,4,5.5,"Routing"),"teco":(5,5.5,11,"Timing ECO"),"sta":(6,5.5,11,"Extract + STA / SI, EM / IR"),"pv":(7,5.5,11,"DRC / LVS / ANT"),
   "feco":(1,5.5,6.5,"Last RTL\nECO"),"eco":(2,6.5,7.5,"ECO netlist\n+ LEC"),"sdf":(0,7.5,11,"Gate sim with SDF"),"dsim":(3,7.5,11,"DFT sim with SDF"),
   "fin":(6,11,13,"Final signoff re-run\n(all checks)"),"gds":(7,13,14.5,"Final GDS\nmerge")},
  links=[("ffp","plc"),("syn","atpg"),("plc","cts"),("cts","rte"),("rte","sta"),("rte","pv"),("gls","feco"),("sta","fin"),("pv","fin"),("fin","gds")],
  hand=[("syn",["plc"],4,"Netlist + SDC v1.0","Netlist v1.0, SDC v1.0, scan DEF"),("syn",["gls"],2,"Netlist v1.0","Netlist v1.0 for gate-level simulation"),
   ("rte",["dsim"],4,"SDF for DFT","Post-route netlist and SDF"),("rte",["sdf"],2,"SDF","Post-route netlist and SDF"),("feco",["eco"],2,"RTL ECO patch","Last RTL patch"),
   ("eco",["teco"],4,"ECO netlist","ECO netlist and change list"),("dsim",["fin"],4,"DFT signoff","DFT simulation signoff"),("sdf",["fin"],2,"Sim signoff","Gate simulation signoff")],
  drop=None, rep=[(4,["teco","sta"],5,6),(4,["pv"],7,7),(2,["sdf"],0,0),(2,["dsim"],3,3)],
  ms=[(0,"RTL v1.0 in"),(1.5,"Netlist v1.0"),(5.5,"Route done"),(11,"ECO cut-off"),(15,"Tapeout")]),
]
# risk tags: phase -> {task: risk number}; overview: (phase index, bar) -> risk number
RISK_TAGS = {"Initial": {"ffp":"R6","drop":"R5"}, "Stable": {"drop":"R5"}, "Final": {"feco":"R1","rte":"R2","fin":"R3","teco":"R4"}}
OV_TAGS = {(0,"ffp"):"R6",(0,"drop"):"R5",(1,"drop"):"R5",(2,"rtl"):"R1",(2,"pr"):"R2",(2,"rev"):"R3",(2,"eco"):"R4"}
BIGGEST = {"Initial":"a wrong macro list restarts the floorplan (R6)","Stable":"RTL v1.0 is late, and Final starts late (R5)","Final":"one late RTL bug or failed check moves tapeout (R1 to R4)"}
CARDS = {
 "Initial": ["Start with:  RTL v0.5 (MBIST already in), macro list, draft SDC","Cut to fit:  no SDF simulation; DRC / LVS is report only; timing does not have to be clean","Done when:  routed database, worst timing and congestion problems listed"],
 "Stable": ["Start with:  RTL v0.9, all features in","Cut to fit:  only one full P&R run; small floorplan changes only; SDF simulation is a first pass","Done when:  few timing and DRC violations left; floorplan, SDC and RTL locked"],
 "Final": ["Start with:  RTL v1.0 (frozen), locked floorplan and SDC","Cut to fit:  only one full P&R run; no RTL change after day 6.5, no layout change after day 11","Done when:  STA, EM / IR, DRC / LVS and SDF simulations all clean, GDS out"],
}
W, H, X0, X1, YTOP, RH, BH = 17.0, 11.0, 2.15, 16.65, 8.35, 0.83, 0.46
RTL, FE, BE, HAND, INK, GRID = "#2F6DB5", "#7A4FA3", "#2E8B57", "#D9822B", "#222222", "#D5D9DE"
HOT, VHOT, GREY = "#E0301E", "#9B0F0F", "#555555"
TINT = {"RTL":"#EEF4FB","FE":"#F4EFF9","BE":"#EEF8F2"}; COL = {"RTL":RTL,"FE":FE,"BE":BE}
DARK = "#3C4754"
SUB = "Project: <name>   |   Kickoff: <date>   |   Each phase = 3 weeks = 15 working days   |   Task durations and round counts are estimates"
rect = lambda: [Geom().poly([(0,0),(1,0),(1,1),(0,1)])]
PINS = [(0,.5),(1,.5),(.5,1),(.5,0)]
pages, TABLES = [], {}
def new(name, title, sub):
    global p
    p = Page(name, W, H); pages.append(p)
    label(.35, 10.35, 14, .45, title, 20, bold=True, text_align=0, text_margin=(0,0))
    label(.35, 10.1, 16, .28, sub, 9, text_align=0, text_color="#666666", text_margin=(0,0))
def box(x, y, w, h, **k):
    k.setdefault("geoms", rect())
    return p.add(ShapeSpec(x=x+w/2, y=y+h/2, w=w, h=h, **k))
def label(x, y, w, h, t, pt=9, **k): return box(x, y, w, h, text=t, font_pt=pt, fill="none", line="none", **k)
def diamond(x, y): box(x-.11, y, .22, .22, geoms=[Geom().poly([(.5,0),(1,.5),(.5,1),(0,.5)])], fill=INK, line="none", name="Milestone")
def pt(s, pin): return (s.x-s.w/2+PINS[pin][0]*s.w, s.y-s.h/2+PINS[pin][1]*s.h)
def band(side, y_top, h, t):
    p.add(ShapeSpec(x=.53, y=y_top-h/2, w=h-.04, h=.38, angle=math.pi/2, text=t, font_pt=13, bold=True, fill=COL[side], line="none", text_color="#FFFFFF", geoms=rect(), name=f"Lane {side}"))
def wire(a, b, ex, **k):
    y0, y1 = a.y, b.y
    mid = [] if abs(y0-y1) < 1e-6 else [(ex,y0),(ex,y1)]
    c = ConnSpec(route=[pt(a,1), *mid, pt(b,0)], src=(a,1), dst=(b,0), end_arrow=4, **k); p.connect(c)
    for (xa,ya),(xb,yb) in zip(c.route, c.route[1:]):            # warn if a line runs through another task
        for q in S.values():
            if q is a or q is b: continue
            if min(xa,xb) < q.x+q.w/2-.01 and max(xa,xb) > q.x-q.w/2+.01 and min(ya,yb) < q.y+q.h/2-.01 and max(ya,yb) > q.y-q.h/2+.01:
                print("WARNING line through task:", p.name, a.text.replace("\n"," "), "->", b.text.replace("\n"," "), "hits", q.text.replace("\n"," "))
def badge(x, y, n):
    p.add(ShapeSpec(x=x, y=y, w=.24, h=.24, geoms=[Geom().ellipse(.5,.5,.5,.5)], text=f"H{n}", font_pt=7.5, bold=True, fill=HAND, line="#FFFFFF", text_color="#FFFFFF", text_margin=(0,0), name=f"Handoff H{n}"))
def risk(x, y, t):
    p.add(ShapeSpec(x=x, y=y, w=.4, h=.24, geoms=rect(), text=t, font_pt=11, bold=True, fill="#FFD400", line="#111111", line_pt=1.5, text_color="#111111", text_margin=(0,0), name=f"Risk {t}"))
def legend(note, reps=True):
    ly = .72
    for x, c, t in ((2.15,RTL,"RTL task"),(3.45,FE,"FE task"),(4.7,BE,"BE task")):
        box(x, ly-.09, .4, .18, fill=c, line="none"); label(x+.45, ly-.13, .8, .26, t, 9, text_align=0)
    diamond(6.11, ly-.11); label(6.28, ly-.13, 1, .26, "Milestone", 9, text_align=0)
    for x, c, pw, t, w in ((7.4,GREY,1.0,"Same-team dependency",1.7),(9.9,HAND,2.0,"Handoff to another team",1.8)):
        p.connect(ConnSpec(route=[(x,ly),(x+.5,ly)], line=c, line_pt=pw, end_arrow=4, straight=True)); label(x+.55, ly-.13, w, .26, t, 9, text_align=0)
    if reps:
        box(12.4, ly-.12, .6, .24, fill="#FBE3E0", line=HOT, line_pt=1.75, dash=True); label(12.4, ly-.12, .6, .24, "xN", 10, bold=True, text_color=HOT); label(13.1, ly-.13, 3.4, .26, "Repeating work, N rounds (estimate)", 9, text_align=0)
    label(2.1, .33, 14, .25, note, 9, text_align=0, text_color="#666666")

# ---------- overview
new("Overview", "9 Weeks to Tapeout, With Half a Day of Buffer", SUB)
wk = lambda w: X0 + (X1-X0)*w/9
S = {}
for i, ph in enumerate(PHASES):
    box(wk(3*i), 9.65, wk(3)-wk(0), .28, text=f"{ph['name']} phase", font_pt=10, bold=True, fill=DARK, line="#FFFFFF", text_color="#FFFFFF")
for w in range(9): box(wk(w), 9.42, wk(1)-wk(0), .23, text=f"Week {w+1}", font_pt=8, fill="#E9ECEF", line="#FFFFFF")
label(.78, 8.5, X0-.83, .7, "Milestones", 10, bold=True, text_align=0, text_margin=(.06,0))
for w, t in ((0,"Start\nRTL v0.5 in"),(3,"Initial done\nRTL v0.9 in"),(6,"Stable done\nRTL v1.0 in"),(9,"Final done\nTapeout")):
    diamond(wk(w), 8.98); x = min(wk(w)-.6, 16.9-1.2); label(x if w else wk(0)-.6, 8.5, 1.2, .46, t, 8, valign=0, text_margin=(0,0), bold=True)
OV_ROWS = [("RTL","RTL fixes and\nsimulation"),("FE","Synthesis, DFT"),("BE","Floorplan, P&R"),("BE","Signoff")]
for i, (side, name) in enumerate(OV_ROWS):
    y = YTOP-RH*(i+1); box(.75, y, X1-.75, RH, fill=TINT[side], line="#FFFFFF", line_pt=1.5)
    label(.78, y, X0-.83, RH, name, 10, bold=True, text_align=0, text_color=COL[side], text_margin=(.06,0))
band("RTL", YTOP, RH, "RTL"); band("FE", YTOP-RH, RH, "FE"); band("BE", YTOP-2*RH, 2*RH, "BE")
OV = [{"rtl":(0,3,13,"RTL fixes for Stable"),"drop":(0,13,15,"v0.9"),"syn":(1,0,3,"Synthesis"),"dft":(1,3,13,"ATPG dry run, SDC cleanup"),"ffp":(2,0,3,"Floorplan"),"pr":(2,3,9,"Place, CTS, route"),"eco":(2,9,13,"Timing ECO x2"),"sig":(3,9,13,"STA, DRC report"),"rev":(3,13,15,"Review")},
      {"rtl":(0,2,12.5,"Critical fixes, gate sim"),"drop":(0,12.5,15,"Freeze"),"syn":(1,0,2,"Synth."),"dft":(1,2,12.5,"ATPG, final SDC, DFT SDF sim"),"ffp":(2,0,2,"FP"),"pr":(2,2,7.5,"Place, CTS, route"),"eco":(2,7.5,12.5,"Timing ECO x3"),"sig":(3,7.5,12.5,"STA, EM / IR, DRC x3"),"rev":(3,12.5,15,"Review")},
      {"rtl":(0,1.5,11,"Gate sim, last ECO, SDF sim"),"syn":(1,0,1.5,"Syn"),"dft":(1,1.5,11,"ATPG, ECO netlist, DFT SDF sim"),"pr":(2,1.5,5.5,"P&R"),"eco":(2,5.5,11,"Timing ECO x4"),"sig":(3,5.5,11,"STA, EM / IR, DRC x4"),"rev":(3,11,14.5,"Re-run, GDS")}]
OS = []
for i, d in enumerate(OV):
    OS.append({})
    for k, (r, a, b, t) in d.items():
        x, x2 = wk(3*i+a/5), wk(3*i+b/5)-.06
        OS[i][k] = S[f"{i}{k}"] = box(x, YTOP-RH*(r+.5)-BH/2, x2-x, BH, text=t, font_pt=8, bold=True, fill=HOT if k == "eco" else COL[OV_ROWS[r][0]], line="none", text_color="#FFFFFF", text_margin=(.01,.01), pins=list(PINS), name=f"Task {t}")
for (i, k), t in OV_TAGS.items(): risk(OS[i][k].x-OS[i][k].w/2+.16, OS[i][k].y+BH/2+.06, t)
for i in (0, 1): wire(OS[i]["drop"], OS[i+1]["syn"], wk(3*i+3)-.03, line=HAND, line_pt=2.0)
for i in range(3): wire(OS[i]["syn"], OS[i]["pr"], wk(3*i+OV[i]["syn"][2]/5)-.03, line=HAND, line_pt=2.0)
for i, ph in enumerate(PHASES):
    x, w = wk(3*i)+.04, wk(3)-wk(0)-.08
    box(x, 1.6, w, 3.2, fill="#F6F7F9", line="#C8CDD2", line_pt=.75, name=f"Card {ph['name']}")
    box(x, 4.4, w, .4, text=f"{ph['name']}: {ph['verdict']}", font_pt=12, bold=True, fill=ph["vcol"], line="none", text_color="#FFFFFF")
    label(x+.1, 3.75, w-.2, .58, "Goal:  "+ph["goal"], 11, bold=True, text_align=0)
    for j, t in enumerate(CARDS[ph["name"]][1:]): label(x+.1, 3.05-.68*j, w-.2, .66, t, 11, text_align=0)
    label(x+.1, 1.68, w-.2, .66, "Biggest risk:  "+BIGGEST[ph["name"]], 11, bold=True, text_align=0, text_color=VHOT)
label(.35, 2.7, 1.75, .8, "What each\nphase covers", 11, bold=True, text_align=0)
legend("Red = timing ECO, the most repeated work. Yellow R tags match the Risks page. Bar lengths are to scale.", reps=False)

# ---------- one page per phase
wd = lambda d: X0 + (X1-X0)*d/DAYS
GAP = .2
hrows = []
for ph in PHASES:
    new(f"{ph['name']} phase", f"{ph['name']} Phase: 3 Weeks", SUB.replace("Each phase = ", "")+f"   |   Goal: {ph['goal']}")
    for i, (side, name) in enumerate(ROWS):
        y = YTOP-RH*(i+1); box(.75, y, X1-.75, RH, fill=TINT[side], line="#FFFFFF", line_pt=1.5)
        label(.78, y, X0-.83, RH, name, 10, bold=True, text_align=0, text_color=COL[side], text_margin=(.06,0))
    for side, a, b, t in TEAMS: band(side, YTOP-RH*a, RH*(b-a), t)
    for w in range(3): box(wd(5*w), 9.65, wd(5)-wd(0), .28, text=f"Week {w+1}", font_pt=10, bold=True, fill=DARK, line="#FFFFFF", text_color="#FFFFFF")
    for d in range(DAYS):
        box(wd(d), 9.42, wd(1)-wd(0), .23, text=f"Day {d+1}", font_pt=8, fill="#E9ECEF", line="#FFFFFF")
        if d: box(wd(d)-.004, YTOP-RH*8, .012 if d % 5 == 0 else .006, RH*8, fill="#AEB6BF" if d % 5 == 0 else GRID, line="none")
    label(.78, 8.5, X0-.83, .7, "Milestones", 10, bold=True, text_align=0, text_margin=(.06,0))
    for d, t in ph["ms"]:
        diamond(wd(d), 8.98); label(min(wd(d)-.6, 16.95-1.2), 8.5, 1.2, .46, t, 9, valign=0, bold=True, text_margin=(0,0))
    T, S, badges = ph["tasks"], {}, []
    for n, ks, r0, r1 in ph["rep"]:
        a, b = wd(min(T[k][1] for k in ks))-.06, wd(max(T[k][2] for k in ks))-GAP+.06; t, u = YTOP-RH*r0-.1, YTOP-RH*(r1+1)+.1
        top = "teco" in ks
        box(a, u, b-a, t-u, fill="#F2A49B" if top else "#FBE3E0", line=VHOT if top else HOT, line_pt=3 if top else 1.75, dash=not top, name="Repeats")
        badges.append((b, t if r0 in (0, 3) else u, n, top))
    for k, (r, a, b, t) in T.items():
        side = ROWS[r][0]
        S[k] = box(wd(a), YTOP-RH*(r+.5)-BH/2, wd(b)-wd(a)-GAP, BH, text=t, font_pt=9, bold=True, fill=COL[side], line="none", text_color="#FFFFFF", text_margin=(.02,.02), pins=list(PINS),
                   name=f"Task {t}".replace("\n"," "), data=[("Owner","<TBD>"),("Start day",f"{a:g}"),("End day",f"{b:g}"),("Status","Not started")])
    for x, y, n, top in badges:
        w = .5 if top else .42
        p.add(ShapeSpec(x=x-w/2+.04, y=y, w=w, h=.25 if top else .2, geoms=rect(), text=f"x{n}", font_pt=12 if top else 10, bold=True, fill=VHOT if top else HOT, line="#FFFFFF", text_color="#FFFFFF", text_margin=(0,0), name="Rounds badge"))
    for k, t in RISK_TAGS[ph["name"]].items(): risk(S[k].x-S[k].w/2+.16, S[k].y+BH/2+.04, t)
    if ph["name"] == "Final": box(wd(14.5), YTOP-RH*7.5-BH/2, wd(.5)-wd(0), BH, text="0.5 day\nbuffer", font_pt=8, bold=True, fill="#FFD400", line="#111111", text_margin=(0,0), name="Buffer")
    elbow = lambda a: wd(T[a][2])-GAP/2
    for a, b in ph["links"]:
        wire(S[a], S[b], elbow(a), line=GREY)
        if T[b][1] < T[a][2]: print("CONFLICT", ph["name"], a, b)
    st, te = S["sta"], S["teco"]
    p.connect(ConnSpec(route=[pt(st,2), pt(te,3)], src=(st,2), dst=(te,3), begin_arrow=4, end_arrow=4, line=GREY))
    for n, (a, bs, edge, short, full) in enumerate(ph["hand"], 1):
        for b in bs:
            if b == "teco":        # enters from above
                fx = (elbow(a)-(te.x-te.w/2))/te.w; te.pins.append((fx,1))
                p.connect(ConnSpec(route=[pt(S[a],1),(elbow(a),S[a].y),(elbow(a),te.y+te.h/2)], src=(S[a],1), dst=(te,4), end_arrow=4, line=HAND, line_pt=2.0))
            else: wire(S[a], S[b], elbow(a), line=HAND, line_pt=2.0)
        y = YTOP-RH*edge; badge(elbow(a), y, n)
        label(elbow(a)+.14, y-.09, .075*len(short)+.1, .18, short, 8, text_align=0, text_margin=(.02,0), text_color="#A85C10", bold=True)
        A, B = T[a], min((T[b] for b in bs), key=lambda q: q[1])
        need = max(A[2], B[1]) if "teco" in bs else B[1]
        hrows.append((ph["name"], f"H{n}", ROWS[A[0]][0], ROWS[B[0]][0], full, A[2], need, A[3], " + ".join(T[b][3] for b in bs)))
    if ph["drop"]:
        n = len(ph["hand"])+1; q = S[ph["drop"][0]]; badge(q.x+q.w/2, q.y+q.h/2, n)
        hrows.append((ph["name"], f"H{n}", "RTL", "FE", ph["drop"][1], 15, 15, T["drop"][3], "Next phase: synthesis"))
    legend("Every day counts as one working day. H numbers match the Handoffs page. Yellow R tags match the Risks page.")

# ---------- tables
def table(cols, rows, h):
    y = 9.5
    t = TABLES[p.name] = {"rows": [], "heights": [], "top": y+.38, "widths": [w for _, w in cols]}
    for i, (vals, fills, colors, bold) in enumerate([([c for c, _ in cols], [DARK]*len(cols), ["#FFFFFF"]*len(cols), True)] + rows):
        hh = .38 if i == 0 else h
        if i: y -= h
        t["rows"].append((vals, fills, colors, bold)); t["heights"].append(hh); x = .35
        for v, f, c, (_, w) in zip(vals, fills, colors, cols):
            box(x, y, w, hh, text=v, font_pt=9, bold=bold, fill=f, line="#C8CDD2", line_pt=.75, text_color=c, text_align=0, text_margin=(.06,.04)); x += w
new("Risk details", "Risk Details", "Based on estimated durations; real tool runtimes for this design decide the answer. Days are working days.")
F = {x["name"]: x["tasks"] for x in PHASES}
span = lambda ph, a, b: F[ph][b][2]-F[ph][a][1]
rnd = lambda ph: (F[ph]["teco"][2]-F[ph]["teco"][1], next(n for n, ks, *_ in next(x for x in PHASES if x["name"] == ph)["rep"] if "teco" in ks))
pr = " / ".join(f"{span(q,'plc','rte'):g}" for q in F); d, n = rnd("Final"); n_eco = n
R, A, G = "#F5B7B1", "#FCF3CF", "#D5F0DC"
RISKS = [
 ("R1", "Last RTL change", "Final", f"Day {F['Final']['feco'][2]:g} is the last RTL patch", "High", f"A bug found later needs a new netlist while signoff is closing, with {15-F['Final']['gds'][2]:g} day of buffer", "Freeze RTL before Final starts; after day 6.5 use metal-only ECO or move tapeout"),
 ("R2", "Full P&R run", "All", f"{pr} days (Initial / Stable / Final)", "High", "Only one run per phase fits. A second run uses up the ECO time", "Lock the floorplan in Stable; split into blocks so only the bad block re-runs"),
 ("R3", "Final signoff re-run", "Final", f"{F['Final']['fin'][2]-F['Final']['fin'][1]:g} days for every check", "High", "STA, DRC / LVS and SDF sims ran on a layout that was still changing, so all must repeat after the last ECO", "Stop layout changes on day 11; reserve machines and licenses for days 11 to 13"),
 ("R4", "Timing ECO", "Final", f"{d:g} days for x{n} rounds, {d/n:.1f} days each", "High", "Does not fit if a round (fix, route, extract, STA) takes 2 days or more", "Run overnight, fix corners in parallel, agree now which violations can be waived"),
 ("R5", "RTL release for next phase", "Initial, Stable", "0 days of slack", "Medium", f"P&R feedback arrives on day {F['Initial']['rte'][2]:g} (Initial) and {F['Stable']['rte'][2]:g} (Stable), leaving {F['Initial']['rtl2'][2]-F['Initial']['rtl2'][1]:g} to {F['Stable']['rtl2'][2]-F['Stable']['rtl2'][1]:g} days to fix RTL", "Send early feedback after placement; defer anything that is not critical"),
 ("R6", "Floorplan before netlist", "Initial", "Starts on day 1 in parallel with synthesis", "Medium", "If the macro list is wrong, floorplan restarts and placement slips", "Get the macro list and area estimate before the phase starts"),
]
TABLE_PT = 10
table([("ID",.6),("Item",1.75),("Phase",1.1),("Time available",2.6),("Risk",.8),("Why",5.1),("How to make it fit",4.35)],
      [([i,a,b,c,r,w,fx], ["#FFD400"]+["#FFFFFF"]*3+[R if r == "High" else A]+["#FFFFFF"]*2, [INK]*7, False) for i,a,b,c,r,w,fx in RISKS], .72)
new("Handoffs", "Team Handoffs by Phase", "Day = working days since the phase started. Slack = needed minus ready, in days. Red: late. Yellow: no slack, so any delay moves the receiving team.")
one = lambda t: t.replace("\n", " ")
tint = {"Initial":"#FFFFFF","Stable":"#F6F7F9","Final":"#FFFFFF"}
table([("Phase",.95),("ID",.65),("From",.75),("To",.75),("Deliverable",4.0),("Sending task",2.9),("Receiving task",3.5),("Ready",.95),("Needed",.95),("Slack",.9)],
      [([ph,i,a,b,full,one(sa),one(sb),f"Day {r:g}",f"Day {nd:g}",f"{nd-r:g} d"], [tint[ph]]*2+[TINT[a],TINT[b]]+[tint[ph]]*5+[R if nd < r else A if nd == r else G], [INK]*2+[COL[a],COL[b]]+[INK]*6, False) for ph,i,a,b,full,r,nd,sa,sb in hrows], .4)

# ---------- risk page: how far each problem would push tapeout
fin = F["Final"]; BUF = DAYS-fin["gds"][2]; run = span("Final","plc","rte"); redo = fin["fin"][2]-fin["fin"][1]; rd = (fin["teco"][2]-fin["teco"][1])/n_eco
zero = sum(1 for q in hrows if q[6]-q[5] <= 0)
new("Risks", "Any One of These Problems Moves Tapeout", "Extra days = time to redo the work at the durations in this plan. All durations are estimates.")
for i, (big, small) in enumerate(((f"{BUF:g} day", "of buffer before tapeout"), (f"{zero} of {len(hrows)}", "team handoffs have no slack"), ("1 run", "of full P&R fits in each phase"))):
    x = .35+5.5*i; box(x, 8.75, 5.3, 1.0, fill="#FBE3E0", line="none", name="Key number")
    label(x+.1, 8.75, 2.2, 1.0, big, 28, bold=True, text_color=VHOT); label(x+2.3, 8.75, 2.9, 1.0, small, 14, text_align=0)
BX, PER = 6.6, .85
label(.35, 8.2, 5, .4, "What could go wrong", 13, bold=True, text_align=0, text_margin=(0,0)); label(BX, 8.2, 5, .4, "Extra days needed (at least)", 13, bold=True, text_align=0, text_margin=(0,0)); label(12.55, 8.2, 4.1, .4, "What we need to avoid it", 13, bold=True, text_align=0, text_margin=(0,0))
BARS = [("R1","RTL bug found late in Final",f"New netlist, then P&R again",fin["syn"][2]-fin["syn"][1]+run,"RTL frozen before Final starts, and metal-only ECOs after day 6.5"),
        ("R2","Final P&R result is not usable","Placement to routing must re-run",run,"Floorplan and SDC locked at the end of Stable"),
        ("R3","Final check finds a violation","One more ECO round, then every check again",rd+redo,"Machines and licenses reserved for days 11 to 13"),
        ("R4","One more timing ECO round","Plan allows only 4 rounds",rd,"Overnight runs, and early agreement on waivers"),
        ("R5","RTL v1.0 arrives a day late","Final starts a day late",1,"RTL team commits to the release date")]
for i, (r, t, why, ex, ask) in enumerate(BARS):
    y = 7.35-1.18*i
    box(.35, y-.5, 16.3, 1.06, fill="#F6F7F9", line="none", name="Row")
    risk(.72, y+.03, r); label(1.05, y+.02, 5.4, .42, t, 16, bold=True, text_align=0, text_margin=(0,0)); label(1.05, y-.4, 5.4, .36, why, 12, text_align=0, text_color="#555555", text_margin=(0,0))
    box(BX, y-.22, BUF*PER, .5, fill="#AEB6BF", line="none", name="Covered by buffer"); box(BX+BUF*PER, y-.22, (ex-BUF)*PER, .5, fill=HOT, line="none", name="Tapeout slip")
    label(BX+ex*PER+.05, y-.22, 1.1, .5, f"+{ex:.1f}".rstrip("0").rstrip("."), 18, bold=True, text_align=0, text_color=VHOT)
    label(12.55, y-.45, 4.05, .96, ask, 13, text_align=0, text_margin=(0,0))
box(BX, 1.42, .3, .18, fill="#AEB6BF", line="none"); label(BX+.35, 1.38, 2, .26, "Covered by the buffer", 11, text_align=0)
box(BX+2.4, 1.42, .3, .18, fill=HOT, line="none"); label(BX+2.75, 1.38, 2, .26, "Moves tapeout", 11, text_align=0)

# ---------- write both files (handoff badges drawn above the arrows)
is_badge = lambda q: q.name.startswith(("Handoff H", "Risk R"))
order = ["Overview","Risks","Initial phase","Stable phase","Final phase","Risk details","Handoffs"]
pages.sort(key=lambda q: order.index(q.name))
export(pages, TABLES, NAME + ".pptx", is_badge)
_sx, _cx = vw._shape_xml, vw._conn_xml
vw._shape_xml = lambda q, m: "" if is_badge(q) and id(q) not in noconn else _sx(q, m)
last = {id(q.conns[-1]): q for q in pages if q.conns}
noconn = {id(b) for q in pages if not q.conns for b in q.shapes}     # pages without arrows draw tags in place
vw._conn_xml = lambda c: _cx(c) + ("".join(_sx(q, {}) for q in last[id(c)].shapes if is_badge(q)) if id(c) in last else "")
save(pages, NAME + ".vsdx", "Three-Phase Implementation Plan")
print("saved", NAME, [q.name for q in pages]); print([(x[0],x[1],x[6]-x[5]) for x in hrows])
