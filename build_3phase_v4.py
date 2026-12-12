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
TEAMS = [("RTL", 0, 2, "RTL Design"), ("FE", 2, 4, "FE"), ("BE", 4, 8, "BE"), ("Cust", 8, 9, "Customer")]
ROWS = [("RTL", "Verification"), ("RTL", "Design"), ("FE", "Synthesis / SDC"), ("FE", "DFT"),
        ("BE", "Floorplan"), ("BE", "Place & Route"), ("BE", "Timing / Power\nSignoff"), ("BE", "Physical Verif.\n/ Tapeout"), ("Cust", "Timing review")]
# tasks: id: (row, start day, end day, label)
# links: (from, to)   handoffs: (from, [to], team line 2=RTL/FE 4=FE/BE, short label, full deliverable)
# repeats: (rounds, [tasks], first row, last row)
PHASES = [
 dict(name="Initial", goal="Prove the floorplan, skew, timing and flow",
  tasks={"tb":(0,0,1.5,"Verif. plan\n& testbench"),"sim":(0,1.5,4,"RTL simulation / coverage"),"gls":(0,4,7,"Gate-level sim\n(zero delay)"),"sdf":(0,10.5,13,"Gate sim\nwith SDF"),
   "spec":(1,0,1.5,"Spec &\nmacro list"),"lint":(1,1.5,4,"Lint / CDC / RDC\n+ RTL fix"),"rtl":(1,4,8.5,"RTL coding for v0.9"),"feco":(1,8.5,9.5,"Functional\nECO"),"fix":(1,9.5,13,"RTL fix from\nP&R report"),"drop":(1,13,15,"Release\nRTL v0.9"),
   "tsyn":(2,0,1.5,"SDC draft +\ntrial synthesis"),"lec":(2,4,6,"LEC"),"sdc":(2,8.5,9.5,"SDC\nupdate"),"eco":(2,9.5,10.5,"ECO netlist\n+ LEC"),"sdrop":(2,13,15,"Release\nSDC v0.9"),
   "dip":(3,0,1.5,"DFT IP RTL gen.\n(JTAG / scan IP)"),"stitch":(3,3,4,"Scan\nstitching"),"atpg":(3,4,8,"ATPG / patterns"),"dsim":(3,10.5,13,"DFT sim\nwith SDF"),"ddrop":(3,13,15,"Release DFT\nIP RTL v0.9"),
   "pdk":(4,0,1.5,"PDK / library\nsetup"),"ffp":(4,1.5,3,"Floorplan &\npower plan"),
   "lopt":(5,1.5,3,"Logic opt"),"pnr":(5,4,8.5,"Place, CTS, route-opt\n(24 h per run)"),"sk":(6,5,8.5,"Skew + timing\ncheck"),"teco":(5,8.5,12,"Timing ECO (biggest problems only)"),
   "sta":(6,8.5,12,"Extract + STA / SI, EM / IR"),"pv":(7,8.5,12,"DRC / LVS / ANT (report only)"),"rev":(6,13,15,"Phase review"),"gds":(7,13,15,"Trial GDS\nmerge"),"cr1":(8,5,12,"Customer reviews timing after every P&R and ECO round"),"cr2":(8,12,13,"Phase\ntiming OK"),"cust":(8,0,1.5,"Timing and\nskew targets")},
  links=[("tb","sim"),("spec","lint"),("lint","rtl"),("rtl","feco"),("feco","fix"),("fix","drop"),("gls","feco",8.5),("stitch","atpg"),("stitch","lec"),("atpg","dsim"),("sdc","eco"),("eco","sdrop"),("pdk","ffp"),("pdk","lopt"),("ffp","pnr",4),("sk","sta"),("pnr","pv"),("pv","gds")],
  hand=[("spec",["ffp"],2,"Macro list","Macro list and area estimate"),("tsyn",["lopt","ffp"],4,"Trial netlist + SDC","Trial netlist and SDC"),
   ("dip",["lopt"],5,"DFT IP RTL","DFT IP RTL (JTAG, scan IP)"),("lopt",["stitch"],4,"Opt netlist","Logic-opt netlist"),
   ("stitch",["pnr"],4,"Scan netlist v0.5","Scan-stitched netlist, scan DEF"),("stitch",["gls"],2,"Scan netlist v0.5","Scan-stitched netlist"),
   ("pnr",["sdc","dsim"],4,"Timing + SDF","Timing report, netlist and SDF"),("pnr",["feco","sdf"],2,"Timing + SDF","Timing report, netlist and SDF"),
   ("feco",["eco"],2,"RTL patch","RTL ECO patch"),("eco",["teco"],4,"ECO netlist","ECO netlist and change list"),
   ("dsim",["rev"],4,"DFT results","DFT simulation results"),("sdf",["rev"],2,"Sim results","Gate simulation results"),
   ("cust",["lopt"],8,"Timing targets","Timing and skew targets"),("sk",["cr1"],7.5,"Reports","Timing and skew report, every round"),("sta",["cr2"],8,"Final report","Signoff timing and skew report"),("cr2",["rev"],8,"Approved","Customer timing approval")],
  drop=[("drop","RTL v0.9 for the Stable phase"),("sdrop","SDC v0.9 for the Stable phase"),("ddrop","DFT IP RTL v0.9 for the Stable phase")], rep=[(3,["sim","lint"],0,1),(2,["teco","sta"],5,6),(3,["pnr","sk"],5,6),(2,["pv"],7,7)],
  ms=[(0,"RTL v0.5 in"),(4,"Scan netlist v0.5"),(8.5,"Route done"),(13,"Customer OK"),(15,"Initial done")]),
 dict(name="Stable", goal="Get nearly clean, and lock the floorplan, SDC and RTL for Final",
  tasks={"sim":(0,0,2.5,"RTL simulation / coverage"),"gls":(0,2.5,5.5,"Gate-level sim\n(zero delay)"),"reg":(0,5.5,7,"RTL regression\nfor v1.0"),"sdf":(0,9,12.5,"Gate sim with SDF\n(first pass)"),
   "lint":(1,0,2.5,"Lint / CDC / RDC\n+ RTL fix"),"rtl":(1,2.5,7,"RTL coding for v1.0 (critical only)"),"feco":(1,7,8,"Functional\nECO"),"fix":(1,8,12.5,"Last RTL fix from P&R\nand simulation"),"drop":(1,12.5,15,"Freeze + release\nRTL v1.0"),
   "tsyn":(2,0,2.5,"Trial synthesis\n(QoR check)"),"lec":(2,2.5,4.5,"LEC"),"sdc":(2,7,8,"Final\nSDC"),"eco":(2,8,9,"ECO netlist\n+ LEC"),"sdrop":(2,12.5,15,"Release\nSDC v1.0"),
   "stitch":(3,1.5,2.5,"Scan\nstitching"),"atpg":(3,2.5,6,"ATPG / patterns"),"dsim":(3,9,12.5,"DFT sim with SDF\n(first pass)"),"ddrop":(3,12.5,15,"Release DFT\nIP RTL v1.0"),
   "ffp":(4,0,1.5,"Floorplan &\npower update"),"lopt":(5,0,1.5,"Logic opt"),"pnr":(5,2.5,7,"Place, CTS, route-opt\n(24 h per run)"),"sk":(6,3.5,7,"Skew + timing\ncheck"),"teco":(5,7,11.5,"Timing ECO"),
   "sta":(6,7,11.5,"Extract + STA / SI, EM / IR"),"pv":(7,7,11.5,"DRC / LVS / ANT"),"rev":(6,12.5,15,"Phase review,\nlock floorplan"),"gds":(7,12.5,15,"Trial GDS\nmerge"),"cr1":(8,3.5,11.5,"Customer reviews timing after every P&R and ECO round"),"cr2":(8,11.5,12.5,"Phase\ntiming OK")},
  links=[("lint","rtl"),("rtl","feco"),("feco","fix"),("fix","drop"),("sim","gls"),("gls","reg"),("reg","feco"),("stitch","atpg"),("stitch","lec"),("atpg","dsim"),("sdc","eco"),("eco","sdrop"),("ffp","pnr",2.5),("sk","sta"),("pnr","pv"),("pv","gds")],
  hand=[("lopt",["stitch"],4,"Opt netlist","Logic-opt netlist"),("stitch",["pnr"],4,"Scan netlist v0.9","Scan-stitched netlist, scan DEF"),("stitch",["gls"],2,"Scan netlist v0.9","Scan-stitched netlist"),
   ("pnr",["sdc","dsim"],4,"Timing + SDF","Timing report, netlist and SDF"),("pnr",["feco","sdf"],2,"Timing + SDF","Timing report, netlist and SDF"),
   ("feco",["eco"],2,"RTL patch","RTL ECO patch"),("eco",["teco"],4,"ECO netlist","ECO netlist and change list"),
   ("dsim",["rev"],4,"DFT results","DFT simulation results"),("sdf",["rev"],2,"Sim results","Gate simulation results"),
   ("sk",["cr1"],7.5,"Reports","Timing and skew report, every round"),("sta",["cr2"],8,"Final report","Signoff timing and skew report"),("cr2",["rev"],8,"Approved","Customer timing approval")],
  drop=[("drop","RTL v1.0 (frozen) for the Final phase"),("sdrop","SDC v1.0 for the Final phase"),("ddrop","DFT IP RTL v1.0 for the Final phase")], rep=[(2,["sim","lint"],0,1),(3,["teco","sta"],5,6),(3,["pnr","sk"],5,6),(3,["pv"],7,7),(2,["sdf"],0,0),(2,["dsim"],3,3)],
  ms=[(0,"RTL v0.9 in"),(2.5,"Scan netlist v0.9"),(7,"Route done"),(12.5,"Customer OK"),(15,"Stable done")]),
 dict(name="Final", goal="Signoff-clean tapeout",
  tasks={"sim":(0,0,2,"Final RTL\nregression"),"gls":(0,2,4.5,"Gate-level sim\n(zero delay)"),"sdf":(0,7,10.5,"Gate sim with SDF"),
   "lint":(1,0,2,"Final lint\n/ CDC / RDC"),"fix":(1,2,5,"RTL fix (critical bugs only)"),"feco":(1,5,6,"Functional\nECO"),
   "tsyn":(2,0,2,"Trial synthesis\n(QoR check)"),"sdc":(2,2,5,"LEC + final SDC signoff"),"eco":(2,6,7,"ECO netlist\n+ LEC"),
   "stitch":(3,1,2,"Scan\nstitching"),"atpg":(3,2,5,"Final ATPG / patterns"),"dsim":(3,7,10.5,"DFT sim with SDF"),
   "ffp":(4,0,1,"Load locked\nfloorplan"),"lopt":(5,0,1,"Logic opt"),"pnr":(5,2,5,"Place, CTS, route-opt\n(24 h per run)"),"sk":(6,3,5,"Skew + timing\ncheck"),"teco":(5,5,10.5,"Timing ECO"),
   "sta":(6,5,10.5,"Extract + STA / SI, EM / IR"),"pv":(7,5,10.5,"DRC / LVS / ANT"),"fin":(6,10.5,12.5,"Final signoff re-run\n(all checks)"),"gds":(7,13.5,15,"Final GDS\nmerge"),"cr1":(8,3,10.5,"Customer reviews timing after every P&R and ECO round"),"cr2":(8,12.5,13.5,"Customer\nsignoff")},
  links=[("sim","gls"),("lint","fix"),("fix","feco"),("gls","feco",5),("stitch","sdc"),("stitch","atpg"),("atpg","dsim"),("ffp","pnr",2),("sk","sta"),("pnr","pv"),("sta","fin"),("pv","fin")],
  hand=[("lopt",["stitch"],4,"Opt netlist","Logic-opt netlist"),("stitch",["pnr"],4,"Scan netlist v1.0","Scan-stitched netlist, scan DEF"),("stitch",["gls"],2,"Scan netlist v1.0","Scan-stitched netlist"),
   ("pnr",["dsim"],4,"SDF for DFT","Post-route netlist and SDF"),("pnr",["sdf"],2,"SDF","Post-route netlist and SDF"),("feco",["eco"],2,"RTL ECO patch","Last RTL patch"),
   ("eco",["teco"],4,"ECO netlist","ECO netlist and change list"),("dsim",["fin"],4,"DFT signoff","DFT simulation signoff"),("sdf",["fin"],2,"Sim signoff","Gate simulation signoff"),
   ("sk",["cr1"],7.5,"Reports","Timing and skew report, every round"),("fin",["cr2"],8,"Final report","Signoff timing and skew report"),("cr2",["gds"],8,"Approved","Customer timing approval")],
  drop=[], rep=[(4,["teco","sta"],5,6),(2,["pnr","sk"],5,6),(4,["pv"],7,7),(2,["sdf"],0,0),(2,["dsim"],3,3)],
  ms=[(0,"RTL v1.0 in"),(2,"Scan netlist v1.0"),(5,"Route done"),(10.5,"ECO cut-off"),(13.5,"Customer OK"),(15,"Tapeout")]),
]
# risk tags: phase -> {task: risk number}; overview: (phase index, bar) -> risk number
RISK_TAGS = {"Initial": {"ffp":"R6","drop":"R5","pnr":"R2","cr2":"R8"}, "Stable": {"drop":"R5","pnr":"R2","cr2":"R8"}, "Final": {"feco":"R1","pnr":"R2","fin":"R3","teco":"R4","lopt":"R7","cr2":"R8"}}
W, H, X0, X1, YTOP, RH, BH = 17.0, 11.0, 2.15, 16.65, 8.35, 0.738, 0.44
RTL, FE, BE, HAND, INK, GRID = "#2F6DB5", "#7A4FA3", "#2E8B57", "#D9822B", "#222222", "#D5D9DE"
HOT, VHOT, GREY = "#E0301E", "#9B0F0F", "#555555"
TINT = {"RTL":"#EEF4FB","FE":"#F4EFF9","BE":"#EEF8F2","Cust":"#F1F2F4"}; COL = {"RTL":RTL,"FE":FE,"BE":BE,"Cust":"#5B6472"}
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
    p.add(ShapeSpec(x=.53, y=y_top-h/2, w=h-.04, h=.38, angle=math.pi/2, text=t, font_pt=8.5 if side == "Cust" else 13, bold=True, fill=COL[side], line="none", text_color="#FFFFFF", geoms=rect(), name=f"Lane {side}"))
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
    for x, c, t in ((2.15,RTL,"RTL task"),(3.3,FE,"FE task"),(4.4,BE,"BE task"),(5.5,"#5B6472","Customer task")):
        box(x, ly-.09, .4, .18, fill=c, line="none"); label(x+.45, ly-.13, 1.1, .26, t, 9, text_align=0)
    diamond(7.11, ly-.11); label(7.25, ly-.13, 1, .26, "Milestone", 9, text_align=0)
    for x, c, pw, t, w in ((8.2,GREY,1.0,"Same-team dependency",1.7),(10.5,HAND,2.0,"Handoff to another team",1.8)):
        p.connect(ConnSpec(route=[(x,ly),(x+.5,ly)], line=c, line_pt=pw, end_arrow=4, straight=True)); label(x+.55, ly-.13, w, .26, t, 9, text_align=0)
    if reps:
        box(12.85, ly-.12, .6, .24, fill="#FBE3E0", line=HOT, line_pt=1.75, dash=True); label(12.85, ly-.12, .6, .24, "xN", 10, bold=True, text_color=HOT); label(13.5, ly-.13, 3.2, .26, "Repeating work, N rounds (estimate)", 9, text_align=0)
    label(2.1, .33, 14, .25, note, 9, text_align=0, text_color="#666666")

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
        if d: box(wd(d)-.004, YTOP-RH*9, .012 if d % 5 == 0 else .006, RH*9, fill="#AEB6BF" if d % 5 == 0 else GRID, line="none")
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
    for k, t in RISK_TAGS[ph["name"]].items(): risk(S[k].x+(S[k].w/2-.16 if t in ("R6","R8") else .16-S[k].w/2), S[k].y+(-BH/2-.04 if t in ("R6","R8") else BH/2+.04), t)
    if ph["name"] == "Final":
        q = S["gds"]; box(q.x-q.w/2, q.y+BH/2+.03, q.w, .24, text="No buffer left", font_pt=9, bold=True, fill="#FFD400", line="#111111", text_margin=(0,0), name="Buffer")
    elbow = lambda a: wd(T[a][2])-GAP/2
    for a, b, *e in ph["links"]:
        wire(S[a], S[b], wd(e[0])-GAP/2 if e else elbow(a), line=GREY)
        if T[b][1] < T[a][2]: print("CONFLICT", ph["name"], a, b)
    st, te = S["sta"], S["teco"]
    p.connect(ConnSpec(route=[pt(st,2), pt(te,3)], src=(st,2), dst=(te,3), begin_arrow=4, end_arrow=4, line=GREY))
    for n, (a, bs, edge, short, full, *e) in enumerate(ph["hand"], 1):
        ex = wd(e[0])-GAP/2 if e else elbow(a)
        for b in bs:
            if b == "teco":        # enters from above
                fx = (elbow(a)-(te.x-te.w/2))/te.w; te.pins.append((fx,1))
                p.connect(ConnSpec(route=[pt(S[a],1),(elbow(a),S[a].y),(elbow(a),te.y+te.h/2)], src=(S[a],1), dst=(te,4), end_arrow=4, line=HAND, line_pt=2.0))
            elif a == "sk":        # straight down, both ways
                q, c = S["sk"], S["cr1"]; ex = q.x; c.pins.append(((q.x-c.x)/c.w+.5, 1))
                p.connect(ConnSpec(route=[pt(q,3),(q.x,c.y+c.h/2)], src=(q,3), dst=(c,4), begin_arrow=4, end_arrow=4, line=HAND, line_pt=2.0))
            else: wire(S[a], S[b], ex, line=HAND, line_pt=2.0)
        y = YTOP-RH*edge; badge(ex, y, n)
        label(ex+.14, y-.09, .075*len(short)+.1, .18, short, 8, text_align=0, text_margin=(.02,0), text_color="#A85C10", bold=True)
        A, B = T[a], min((T[b] for b in bs), key=lambda q: q[1])
        need = max(A[2], B[1]) if "teco" in bs else B[1]
        if a == "sk": A = (A[0], A[1], B[1], A[3])
        hrows.append((ph["name"], f"H{n}", ROWS[A[0]][0], ROWS[B[0]][0], full, A[2], need, A[3], " + ".join(T[b][3] for b in bs)))
    for j, (k, text) in enumerate(ph["drop"], len(ph["hand"])+1):
        q = S[k]; badge(q.x+q.w/2, q.y+q.h/2, j)
        hrows.append((ph["name"], f"H{j}", ROWS[T[k][0]][0], "BE", text, 15, 15, T[k][3], "Next phase: logic opt"))
    legend("One P&R run (placement to route-opt) takes 24 hours. H numbers match the Handoffs pages. Yellow R tags match the Risks page.")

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
pr = " / ".join(f"x{next(n for n, ks, *_ in q['rep'] if 'pnr' in ks)}" for q in PHASES); d, n = rnd("Final"); n_eco = n
R, A, G = "#F5B7B1", "#FCF3CF", "#D5F0DC"
RISKS = [
 ("R1", "Last RTL change", "Final", f"Day {F['Final']['feco'][2]:g} is the last RTL patch", "High", f"A bug found later needs a new netlist while signoff is closing, with no buffer", "Freeze RTL before Final starts; after day 6 use metal-only ECO or move tapeout"),
 ("R2", "P&R with strict skew", "All", f"{pr} rounds (Initial / Stable / Final), 1.5 days each", "High", "A CTS change needs a new 24-hour P&R run, and timing ECOs can disturb the skew again", "Agree the skew limit now; lock the CTS settings in Stable; start every run in the evening"),
 ("R3", "Final signoff re-run", "Final", f"{F['Final']['fin'][2]-F['Final']['fin'][1]:g} days for every check", "High", "STA, DRC / LVS and SDF sims ran on a layout that was still changing, so all must repeat after the last ECO", "Stop layout changes at day 10.5; reserve machines and licenses until day 12.5"),
 ("R4", "Timing ECO", "Final", f"{d:g} days for x{n} rounds, {d/n:.1f} days each", "High", "Does not fit if a round (fix, route, extract, STA) takes 2 days or more", "Run overnight, fix corners in parallel, agree now which violations can be waived"),
 ("R5", "RTL and DFT IP RTL release", "Initial, Stable", "0 days of slack", "Medium", f"P&R feedback arrives on day {F['Initial']['pnr'][2]:g} (Initial) and {F['Stable']['pnr'][2]:g} (Stable), leaving 4.5 to 5.5 days to fix RTL", "Send early feedback after placement; defer anything that is not critical"),
 ("R6", "Floorplan before netlist", "Initial", "1.5 days, on a trial netlist", "Medium", "If the macro list is wrong, floorplan restarts and placement slips", "Get the macro list and area estimate before the phase starts"),
 ("R7", "Scan netlist round trip", "All", f"{F['Final']['pnr'][1]:g} days in Final, before placement", "Medium", "BE logic opt, DFT scan stitching and placement run one after another, so a scan rule error repeats both", "Check scan rules on the DFT IP RTL before each phase; agree both handoff times"),
 ("R8", "Customer timing review", "All", "1 day at the end of each phase", "High", "A late reply or a rejected result holds up the next phase or tapeout", "Book reviewers now; agree pass limits and a 1-day reply time"),
]
TABLE_PT = 10
table([("ID",.6),("Item",1.75),("Phase",1.1),("Time available",2.6),("Risk",.8),("Why",5.1),("How to make it fit",4.35)],
      [([i,a,b,c,r,w,fx], ["#FFD400"]+["#FFFFFF"]*3+[R if r == "High" else A]+["#FFFFFF"]*2, [INK]*7, False) for i,a,b,c,r,w,fx in RISKS], .72)
for PG, TI, PS in (("Handoffs 1","Team Handoffs: Initial",("Initial",)),("Handoffs 2","Team Handoffs: Stable",("Stable",)),("Handoffs 3","Team Handoffs: Final",("Final",))):
  new(PG, TI, "Day = working days since the phase started. Slack = needed minus ready, in days. Red: late. Yellow: no slack, so any delay moves the receiving team.")
  one = lambda t: t.replace("\n", " ")
  tint = {"Initial":"#FFFFFF","Stable":"#F6F7F9","Final":"#FFFFFF"}
  table([("Phase",.95),("ID",.65),("From",.75),("To",.75),("Deliverable",4.8),("Receiving task",5.6),("Ready",.95),("Needed",.95),("Slack",.9)],
        [([ph,i,a,b,full,one(sb),f"Day {r:g}",f"Day {nd:g}",f"{nd-r:g} d"], [tint[ph]]*2+[TINT[a],TINT[b]]+[tint[ph]]*4+[R if nd < r else A if nd == r else G], [INK]*2+[COL[a],COL[b]]+[INK]*5, False) for ph,i,a,b,full,r,nd,sa,sb in hrows if ph in PS], .3)

# ---------- risk page: how far each problem would push tapeout
fin = F["Final"]; BUF = DAYS-fin["gds"][2]; run = span("Final","pnr","pnr"); redo = fin["fin"][2]-fin["fin"][1]; rd = (fin["teco"][2]-fin["teco"][1])/n_eco
zero = sum(1 for q in hrows if q[6]-q[5] <= 0)
new("Risks", "Any One of These Problems Moves Tapeout", "Extra days = time to redo the work at the durations in this plan. All durations are estimates.")
for i, (big, small) in enumerate(((f"{BUF:g} days", "of buffer before tapeout"), (f"{zero} of {len(hrows)}", "team handoffs have no slack"), ("2 runs", "of full P&R fit in the Final phase"))):
    x = .35+5.5*i; box(x, 8.75, 5.3, 1.0, fill="#FBE3E0", line="none", name="Key number")
    label(x+.1, 8.75, 2.2, 1.0, big, 28, bold=True, text_color=VHOT); label(x+2.3, 8.75, 2.9, 1.0, small, 14, text_align=0)
BX, PER = 6.6, .85
label(.35, 8.2, 5, .4, "What could go wrong", 13, bold=True, text_align=0, text_margin=(0,0)); label(BX, 8.2, 5, .4, "Extra days needed (at least)", 13, bold=True, text_align=0, text_margin=(0,0)); label(12.55, 8.2, 4.1, .4, "What we need to avoid it", 13, bold=True, text_align=0, text_margin=(0,0))
BARS = [("R1","RTL bug found late in Final","Logic opt, scan stitching, then two P&R rounds",fin["stitch"][2]-fin["lopt"][1]+run,"RTL frozen before Final starts, and metal-only ECOs after day 6"),
        ("R8","Customer rejects the final timing","One more ECO round, every check, then review again",rd+redo+1,"Pass limits agreed now, and a 1-day reply"),
        ("R3","Final check finds a violation","One more ECO round, then every check again",rd+redo,"Machines and licenses reserved until day 12.5"),
        ("R2","Final P&R misses the skew limit","One more CTS tuning and P&R round",run/2,"Skew limit agreed now, CTS settings locked in Stable"),
        ("R4","One more timing ECO round","Plan allows only 4 rounds",rd,"Overnight runs, and early agreement on waivers"),
        ("R5","RTL v1.0 or DFT IP RTL is a day late","Final starts a day late",1,"RTL and DFT teams commit to the release date")]
for i, (r, t, why, ex, ask) in enumerate(BARS):
    y = 7.4-1.06*i
    box(.35, y-.45, 16.3, .96, fill="#F6F7F9", line="none", name="Row")
    risk(.72, y+.03, r); label(1.05, y+.02, 5.4, .42, t, 16, bold=True, text_align=0, text_margin=(0,0)); label(1.05, y-.4, 5.4, .36, why, 12, text_align=0, text_color="#555555", text_margin=(0,0))
    if BUF: box(BX, y-.22, BUF*PER, .5, fill="#AEB6BF", line="none", name="Covered by buffer")
    box(BX+BUF*PER, y-.22, (ex-BUF)*PER, .5, fill=HOT, line="none", name="Tapeout slip")
    label(BX+ex*PER+.05, y-.22, 1.1, .5, f"+{ex:.1f}".rstrip("0").rstrip("."), 18, bold=True, text_align=0, text_color=VHOT)
    label(12.55, y-.45, 4.05, .96, ask, 13, text_align=0, text_margin=(0,0))
if BUF:
    box(BX, 1.42, .3, .18, fill="#AEB6BF", line="none"); label(BX+.35, 1.38, 2, .26, "Covered by the buffer", 11, text_align=0)
    box(BX+2.4, 1.42, .3, .18, fill=HOT, line="none"); label(BX+2.75, 1.38, 2, .26, "Moves tapeout", 11, text_align=0)

# ---------- write both files (handoff badges drawn above the arrows)
is_badge = lambda q: q.name.startswith(("Handoff H", "Risk R"))
order = ["Initial phase","Stable phase","Final phase","Risks","Risk details","Handoffs 1","Handoffs 2","Handoffs 3"]
pages.sort(key=lambda q: order.index(q.name))
export(pages, TABLES, NAME + ".pptx", is_badge)
_sx, _cx = vw._shape_xml, vw._conn_xml
vw._shape_xml = lambda q, m: "" if is_badge(q) and id(q) not in noconn else _sx(q, m)
last = {id(q.conns[-1]): q for q in pages if q.conns}
noconn = {id(b) for q in pages if not q.conns for b in q.shapes}     # pages without arrows draw tags in place
vw._conn_xml = lambda c: _cx(c) + ("".join(_sx(q, {}) for q in last[id(c)].shapes if is_badge(q)) if id(c) in last else "")
save(pages, NAME + ".vsdx", "Three-Phase Implementation Plan")
print("saved", NAME, [q.name for q in pages]); print([(x[0],x[1],x[6]-x[5]) for x in hrows])
