"""Three phases (Initial / Stable / Final), 3 weeks each -> Visio + PowerPoint.
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python -B build_3phase_v18.py <new file name, no extension>
Times are working days from the start of the phase. All durations are estimates except the 24-hour P&R run and the 3-hour fill, merge and extraction (drawn as half a day)."""
import sys
CUST = sys.argv[2:] == ["customer"]      # add the word customer for the copy without risks and internal handoffs
if len(sys.argv) != 2 and not CUST: sys.exit(__doc__)
import flowlib_v9 as F
from flowlib_v9 import *
F.OWN.update(lsim="RTL", vec2="RTL")
FREEZE = False      # user, 2026-12-11: customer margins may change in Final
OVERNOTE = "Final has a 3-week target. It is half a day over today and likely 1.5 to 2.5 days over, mainly because new IR vectors are very likely needed. R: see Risks."       # customer copy: note under the Final chart
_new = new
def new(n, t, s): return _new(n, t, s.replace("Internal use. ", "").replace("Internal use", "") if CUST else s)      # user, 2026-12-12: share everything with the customer
def loop(t): return {"lsdf":(8,t,t+.5,"SDF"),"lsim":(8,t+.5,t+1.5,"Sim,\nvectors"),"lir":(8,t+1.5,t+2.5,"Dynamic\nIR"),"lfix":(8,t+2.5,t+3.5,"P&R\nfix"),"lir2":(8,t+3.5,t+4.5,"IR\nrecheck")}
def ecohand(p, a, b, ra, rb): return [("pnr",["sk"],6,"SPEF, skew result","Netlist and SPEF out, skew result back, each P&R round",{"v":1,"both":1,"x":p,"l":(.07,0),"kind":"round","ready":p}),
 ("sta",["teco"],6,"ECO script","Timing ECO script, each ECO round",{"v":1,"x":a,"bx":-.27,"l":(.07,0),"kind":"round","ready":ra}),("teco",["sta"],6,"SPEF","Netlist and SPEF, each ECO round",{"v":1,"x":b,"bx":-.27,"l":(.07,0),"kind":"round","ready":rb})]
looplinks = [("pnr","lsdf"),("lir","lfix"),("lfix","lir2")]
loophand = [("lsdf",["lsim"],9,"","Netlist and SDF, for IR vectors"),("lsim",["lir"],9,"","Simulation vectors (VCD)")]
PNR, SK = "Place, CTS, route-opt\n(24 h per run)", "STA and skew check (clock, input, output):\nplace, CTS (go / stop), route"
ECO, STA = "Run FE's timing ECO script: place,\nroute, extract; clock tree frozen", "STA / SI setup + hold (+ scan), skew,\nLEC; write timing ECO script"
REV = "Customer reviews each round; work continues"
def endgame(v, nxt):      # last 3.5 days of Initial and Stable
    return {"reg":(0,12.5,14.25,f"Regression on\nRTL {v} + DFT IP"),"chk":(1,11.5,12.5,"Sim, DFT\nfixes, lint"),"drop":(1,14.25,15,f"RTL\n{v}"),
     "tsyn2":(2,12.5,13.25,"Trial\nsynth."),"sdrop":(2,14.25,15,f"SDC\n{v}"),"dchk":(3,13.25,14.25,"Coverage\ncheck"),"ddrop":(3,14.25,15,f"DFT IP\n{v}"),
     "ctst":(5,11.5,13.5,f"CTS, I/O skew,\npower-grid tuning"),"bdrop":(5,13.5,15,"Release\nBE setup"),"gds":(7,12,13.5,"Trial fill,\nGDS merge"),"cr2":(9,11,12,"OK to\ngo on?")}
endlinks = looplinks+[("sdf","chk",{"e":11.5}),("fix","chk"),("chk","drop"),("reg","drop",{"e":14.25}),("tsyn2","sdrop"),("dchk","ddrop"),("teco","ctst"),("ctst","bdrop"),("pv","gds")]
endhand = loophand+[("lir2",["rev"],8,"IR result","Dynamic IR result",{"e":13.5}),("chk",["tsyn2"],2,"RTL","RTL with the simulation and DFT fixes"),("tsyn2",["dchk"],3,"Netlist","Trial netlist for the coverage check"),("dchk",["drop"],2,"Coverage","Trial test coverage result",{"l":(-.06,0)}),("sta",["cr2"],9,"Report","Trial timing, clock + I/O skew report",{"e":11,"l":(.06,.82)}),("dsim",["chk"],3,"DFT sim","DFT simulation results",{"e":11.5}),
           ("cr2",["rev"],9,"OK to go on","Customer comments, OK to go on",{"e":13.5})]
drops = lambda v: [("drop",f"RTL {v}, checked","BE"),("sdrop",f"SDC {v}: functional, scan, I/O skew","BE"),("ddrop",f"DFT IP RTL {v}, checked with the RTL: lint, JTAG sim, scan rules","BE")]
PH = [
 dict(name="Initial", goal="Prove the floorplan, clock tree, I/O paths and flow; first trial timing",
  T={"tb":(0,0,1.5,"Verif. plan,\ntestbench"),"sim":(0,2,4,"RTL simulation\n+ coverage"),"gls":(0,4,7,"Gate-level sim\n(zero delay)"),"sdf":(0,9,11.5,"Gate sim with SDF"),
   "spec":(1,0,1.5,"RTL v0.5,\nmacro list"),"lint":(1,2,4,"Lint / CDC / RDC\n+ RTL fix"),"rtl":(1,4,8,"RTL coding for v0.9"),"fix":(1,8,11.5,"RTL fixes from P&R\nand simulation"),
   "tsyn":(2,0,1.5,"SDC + I/O skew,\ntrial synth."),"lec":(2,4,5,"LEC, merge\nscan SDC"),"sdc":(2,8,9,"SDC\nupdate"),
   "dip":(3,0,1.5,"DFT IP RTL\n(JTAG, scan)"),"stitch":(3,3,4,"Scan\nstitch"),"atpg":(3,5,8,"ATPG + JTAG check"),"atpg2":(3,8,9,"Update\npatterns"),"dsim":(3,9,11.5,"DFT sim with SDF"),
   "pdk":(4,0,1.5,"PDK / library\nsetup"),"ffp":(4,2,3,"Floorplan,\nports"),"ctsp":(4,3,4,"CTS + I/O\nskew plan"),"lopt":(5,2,3,"Logic\nopt"),"pnr":(5,4,8,PNR),"teco":(5,8,11,ECO),
   "sk":(6,4.5,8,SK),"sta":(6,8,11,STA),"rev":(6,13.5,15,"Phase\nreview"),"pv":(7,8.5,11,"DRC / LVS / ANT,\nEM / IR (report)"),"cr1":(9,6,11,REV),**loop(8.5),**endgame("v0.9","Stable")},
  links=[("tb","sim"),("spec","lint"),("sim","gls"),("lint","rtl"),("rtl","fix"),("gls","rtl",{"v":1}),("lec","sdc"),("sk","sdc"),("stitch","atpg"),("atpg","atpg2"),("atpg2","dsim"),("dsim","dchk"),("pdk","ffp"),("ffp","ctsp"),("ctsp","pnr",{"into":1,"e":4.3}),("pnr","teco"),("sk","sta"),("pnr","pv")]+endlinks,
  start=[("tsyn","Customer","Timing margins, skew limits and conditions")],
  hand=[("spec",["ffp","lopt"],2,"RTL v0.5","RTL v0.5, macro list",{"e":1.57}),("tsyn",["ffp","lopt"],3,"SDC","SDC with I/O skew limits; trial netlist",{"e":1.75}),("dip",["lopt"],4,"DFT IP","DFT IP RTL (JTAG, scan IP)",{"e":1.93}),
   ("lopt",["stitch"],4,"Opt netlist","Logic-opt netlist",{"l":(-.06,.24)}),("stitch",["pnr"],4,"Scan","Scan-stitched netlist, scan DEF"),("stitch",["lec"],3,"Scan SDC","Scan shift / capture constraints, for FE to merge"),("stitch",["gls"],2,"Scan netlist","Scan-stitched netlist"),
   ("lec",["pnr"],4,"LEC OK","LEC result; one merged SDC (functional + scan)",{"into":1,"kind":"gate"}),
   ("pnr",["atpg2"],4,"Netlist","Post-route netlist and SDF",{"l":(.06,-.3)}),("atpg",["fix"],3,"Coverage","Test coverage report, RTL changes needed",{"l":(-.24,0)}),("pnr",["fix","sdf"],2,"Netlist, SDF","Netlist, SDF and congestion report"),("sdc",["teco"],4,"SDC","Updated SDC",{"into":1}),
   *ecohand(5, 8.6, 10.05, 8.5, 9.5),("sk",["cr1"],7.5,"Reports","Timing, clock + I/O skew, each round",{"v":1,"x":6.3,"kind":"round","ready":6}),("cr1",["sk"],7.5,"New margins","Customer changes: uncertainty, derates, skew conditions",{"v":1,"x":7.5,"l":(-.1,-.25),"kind":"round","ready":7})]+endhand,
  drops=drops("v0.9"), reps=[(2,2,4,0,1,0,"top"),(2,4,8,5,6,0,"left"),(2,8,11,5,6,1,"bottom"),(2,8.5,11,7,7,0,"left"),("1 fits",8.5,13,8,8,1,"top"),("1 fits",11.5,14.25,1,3,1,"bottom"),(4,6,11,9,9,1,"left")], reject=None,
  tags={"ffp":"R6 bc","lopt":"R7 bc","pnr":"R2","drop":"R5 to","lir2":"R12 bc"}, ms=[(0,"RTL v0.5 and\ntargets in"),(4,"Scan netlist"),(8,"Route done"),(12,"Customer\nreview done"),(15,"Initial done")]),
 dict(name="Stable", goal="Nearly clean on RTL v0.9; CTS trial of v1.0; lock floorplan, I/O and CTS",
  T={"sim":(0,0,2.5,"RTL simulation\n+ coverage"),"gls":(0,2.5,5.5,"Gate-level sim\n(zero delay)"),"sdf":(0,10,11.5,"Gate sim\nwith SDF"),
   "lint":(1,0,2.5,"Lint / CDC / RDC\n+ RTL fix"),"rtl":(1,2.5,6.5,"RTL coding for v1.0\n(critical only)"),"feco":(1,6.5,7.5,"Func.\nECO"),"fix":(1,10,11.5,"Last RTL fixes"),
   "lec":(2,2.5,3.5,"LEC, merge\nscan SDC"),"sdc":(2,6.5,7.5,"SDC\nupdate"),"eco":(2,7.5,8.25,"ECO\nnet"),"rst":(3,8.25,9,"Re-\nstitch"),
   "stitch":(3,1.5,2.5,"Scan\nstitch"),"atpg":(3,3.5,6.5,"ATPG + JTAG check"),"atpg2":(3,9,10,"Update\npatterns"),"dsim":(3,10,11.5,"DFT sim\nwith SDF"),
   "ffp":(4,0,1.5,"Floorplan, I/O,\nCTS update"),"lopt":(5,0,1.5,"Logic opt"),"pnr":(5,2.5,6.5,PNR),"teco":(5,6.5,11,ECO),
   "sk":(6,3,6.5,SK),"sta":(6,6.5,11,STA),"rev":(6,13.5,15,"Phase\nreview"),"pv":(7,7,11,"DRC / LVS / ANT, EM / IR (trial)"),"cr1":(9,4.5,11,REV),**loop(6.5),**endgame("v1.0","Final"),"ctst":(5,11.5,13.25,"CTS, I/O skew,\npower-grid tuning"),"bdrop":(5,13.25,14.5,"v1.0 trial: place,\nCTS only; lock"),"rev":(6,13.5,15,"Phase review,\nv1.0 CTS skew")},
  links=[("sim","gls"),("lint","rtl"),("rtl","feco"),("feco","fix"),("gls","rtl",{"v":1}),("sdc","eco"),("rst","atpg2"),("lec","sdc"),("sk","sdc"),("stitch","atpg"),("atpg2","dsim"),("dsim","dchk"),("ffp","pnr",{"into":1,"e":2.8}),("pnr","teco"),("sk","sta"),("pnr","pv")]+endlinks,
  start=[("lopt","RTL, FE, DFT","RTL v0.9, SDC, DFT IP RTL")],
  hand=[("lopt",["stitch"],4,"Opt netlist","Logic-opt netlist",{"l":(-.06,.24)}),("stitch",["pnr"],4,"Scan","Scan-stitched netlist, scan DEF"),("stitch",["lec"],3,"Scan SDC","Scan shift / capture constraints, for FE to merge"),("stitch",["gls"],2,"Scan netlist","Scan-stitched netlist"),
   ("lec",["pnr"],4,"LEC OK","LEC result; one merged SDC (functional + scan)",{"into":1,"kind":"gate"}),
   ("atpg",["feco"],3,"Coverage","Test coverage report, RTL changes needed",{"l":(-.24,0)}),("pnr",["feco"],2,"Congestion","Congestion report",{"l":(-.24,0)}),("feco",["eco"],2,"RTL ECO","RTL ECO patch"),
   ("eco",["rst"],3,"ECO net","ECO netlist for re-stitch"),("rst",["teco"],4.5,"Re-stitched","Re-stitched ECO netlist (chains traced), scan DEF; updated SDC from FE",{"v":1,"from":"DFT, FE","l":(-.24,0)}),("teco",["dsim"],4,"SDF","Post-ECO netlist and SDF",{"out":1,"e":10}),("teco",["sdf"],2,"SDF","Post-ECO netlist and SDF",{"out":1,"e":10}),
   *ecohand(3.5, 7.1, 8.6, 7, 8),("sk",["cr1"],7.5,"Reports","Timing, clock + I/O skew, each round",{"v":1,"x":4.8,"kind":"round","ready":4.5}),("cr1",["sk"],7.5,"New margins","Customer changes: uncertainty, derates, skew conditions",{"v":1,"x":6.0,"l":(-.1,-.25),"kind":"round","ready":5.5})]+endhand+[("tsyn2",["bdrop"],4,"v1.0 netlist","Trial netlist of RTL v1.0: no logic opt, scan not stitched",{"l":(.06,-.2)}),("bdrop",["rev"],6,"SPEF","Netlist and SPEF, placement / CTS trial of v1.0",{"v":1,"x":14.1,"l":(.07,0),"ready":14.5})],
  drops=drops("v1.0"), reps=[(2,0,2.5,0,1,0,"top"),(2,2.5,6.5,5,6,0,"left"),(3,6.5,11,5,6,1,"bottom"),(3,7,11,7,7,0,"left"),("1 fits",6.5,11,8,8,1,"top"),("1 fits",11.5,14.25,1,3,1,"bottom"),(5,4.5,11,9,9,1,"left")], reject=None,
  tags={"lopt":"R7 bc","pnr":"R2","bdrop":"R2 tr","drop":"R5 to","lir2":"R12 bc"}, ms=[(0,"RTL, SDC, DFT IP\nv0.9 in"),(2.5,"Scan netlist"),(6.5,"Route done"),(12,"Customer\nreview done"),(15,"Stable done")]),
 dict(name="Final", goal="Signoff-clean tapeout on RTL v1.0, approved by the customer",
  T={"gls":(0,2,4,"Gate-level sim\n(zero delay)"),"sdf":(0,7.5,11,"Gate sim with SDF\n(interim layout)"),**loop(6),"vec2":(8,11.5,12.5,"Final\nvectors"),"sdf2":(0,11.5,13.5,"Gate sim with SDF\n(final layout)"),
   "efix":(1,2,4,"Emergency RTL fix\n(with approval)"),"feco":(1,4,5,"Func.\nECO"),"lec":(2,2,3,"LEC, SDC\ncheck" if FREEZE else "LEC, SDC\nupdate"),"eco":(2,5,5.75,"ECO\nnet"),"rst":(3,5.75,6.5,"Re-\nstitch"),
   "stitch":(3,1,2,"Scan\nstitch"),"atpg":(3,3,5.75,"ATPG + JTAG check"),"atpg2":(3,6.5,7.5,"Update\npatterns"),"dsim":(3,7.5,11,"DFT sim with SDF\n(interim layout)"),"pchk":(3,11.5,12.5,"Pattern\ncheck"),"dsim2":(3,12.5,13.5,"DFT sim\n(final)"),"ir2":(8,12.5,13.5,"Final\nIR"),
   "ffp":(4,0,1,"Load FP,\nI/O, CTS"),"lopt":(5,0,1,"Logic\nopt"),"pnr":(5,2,6,PNR),"teco":(5,6,11,"Run FE's ECO script (3 timing + 1 IR fix\nround): place, route, extract; clock tree frozen"),"sk":(6,2.5,6,SK),"sta":(6,6,11,"STA / SI (+ scan), skew, LEC; new margins\ninto SDC; skew recheck after IR fix; ECO script"),"fin":(6,11.5,13.5,"Final STA / SI (+ scan),\nall corners, skew, LEC"),
   "pv":(7,6.5,11,"DRC / LVS / ANT, EM / IR"),"gds":(7,11,11.5,"3 h"),"pvs":(7,11.5,13.5,"DRC / LVS / ANT,\nEM / IR signoff"),"tap":(7,14.5,15.5,"Tapeout\npackage"),"cr1":(9,4,11,"Customer reviews each round; margins and skew conditions frozen" if FREEZE else REV),"cr2":(9,13.5,14.5,"Accept\ntiming?")},
  links=[("gls","efix",{"v":1}),("efix","feco"),("rst","atpg2"),("stitch","atpg"),("atpg2","dsim"),("ffp","pnr",{"into":1,"e":2.3}),("pnr","teco"),("sk","sta"),("pnr","pv"),("pv","gds"),("gds","pvs"),("pvs","tap"),("pchk","dsim2"),("lir2","gds",{"e":11})]+looplinks+[("ir2","tap",{"e":14.33})],
  start=[("lopt","RTL, FE, DFT","RTL v1.0 frozen, SDC, DFT IP RTL")],
  hand=[("lopt",["stitch"],4,"Opt netlist","Logic-opt netlist",{"l":(-.06,.24)}),("stitch",["pnr"],4,"Scan","Scan-stitched netlist, scan DEF"),("stitch",["lec"],3,"Scan SDC","Scan shift / capture constraints, for FE to merge"),("stitch",["gls"],2,"Scan netlist","Scan-stitched netlist"),
   ("lec",["pnr"],4,"LEC OK","LEC result; one merged SDC (functional + scan)",{"l":(.06,-.2),"into":1,"kind":"gate"}),("feco",["eco"],2,"RTL ECO","Emergency RTL patch"),
   ("eco",["rst"],3,"ECO net","ECO netlist for re-stitch"),("rst",["teco"],4.5,"Re-stitched","Re-stitched ECO netlist (chains traced), scan DEF",{"v":1,"l":(-.24,0)}),("teco",["dsim"],4,"Interim SDF","Netlist and SDF after ECO round 1",{"out":1,"e":7.5}),("teco",["sdf"],2,"Interim SDF","Netlist and SDF after ECO round 1",{"out":1,"e":7.5}),
   ("gds",["pchk"],4,"Final SDF","Final netlist and SDF",{"e":11.5,"l":(-.24,0)}),("gds",["sdf2","vec2"],2,"Final SDF","Final netlist and SDF",{"e":11.5,"l":(-.24,0)}),("vec2",["ir2"],9,"","Simulation vectors (VCD), final layout",{"e":12.5}),
   *ecohand(3, 6.7, 8.3, 6.5, 7.25),("sk",["cr1"],7.5,"Reports","Timing, clock + I/O skew, each round",{"v":1,"x":4.35,"kind":"round","ready":4}),("cr1",["sk"],7.5,"Comments" if FREEZE else "New margins","Customer comments; changes only by written request" if FREEZE else "Customer changes: uncertainty, derates, skew conditions",{"v":1,"x":5.6,"l":(-.1,-.25),"kind":"round","ready":5})]+loophand+[
   ("fin",["cr2"],9,"Report","Signoff timing, clock + I/O skew report",{"e":13.5,"l":(-.06,1.36)}),("sta",["gds"],7,"","Timing is clean",{"e":11}),("gds",["fin"],7,"SPEF","Final netlist and SPEF",{}),("dsim2",["tap"],4,"DFT signoff","DFT signoff: chains, patterns, JTAG, SDF simulation",{"e":13.86}),("sdf2",["tap"],2,"Sim signoff","Gate simulation signoff",{"e":13.86}),("cr2",["tap"],9,"OK","Customer acceptance in writing")],
  drops=[], reps=[(2,2,6,5,6,0,"left"),(4,6,11,5,6,1,"bottom"),(3,6.5,11,7,7,0,"left"),("1 fits",6,10.5,8,8,1,"top"),("0 fits",3,5.75,3,3,1,"mid"),(6,4,11,9,9,1,"left")], reject=("cr2","teco",14.1,11.9,5.22),
  tags={"feco":"R1","lopt":"R7 bc","pnr":"R2","teco":"R4","sta":"R16 bl","fin":"R3","cr2":"R8 bc","pv":"R9 tc","ir2":"R11","atpg":"R13 bc","lir2":"R12 bc"}, ms=[(0,"RTL, SDC, DFT IP\nv1.0 in"),(2,"Scan netlist"),(6,"Route done"),(11,"ECO cut-off"),(13.5,"IR, DFT\nsignoff"),(14.5,"Customer\naccepts"),(15.5,"Tapeout")]),
]
rows = {}
PAIRS = {("eco","rst"),("rst","teco"),("lopt","stitch"),("stitch","pnr"),("atpg","fix"),("atpg","feco"),("sk","cr1"),("cr1","sk"),("teco","sta"),("sta","teco"),("lsdf","lsim"),("lsim","lir"),("chk","tsyn2"),("tsyn2","dchk"),("gds","sdf2"),("vec2","ir2"),("fin","cr2"),("cr2","tap")}
_KEY = {"Initial":(1,5,6,12,15,16,17,18,19,24,25,26), "Stable":(1,2,3,9,15,16,17,18,19,24,25,26), "Final":(1,2,3,14,15,16,17,18,19,20,23)}   # the chain to tapeout and the red loops
def crit(n):
    q = next(z for z in PH if z["name"] == n); a = len(q["start"]); b = a+len(q["hand"])
    return {f"H{i}" for i in list(range(1,a+1))+list(range(b+1,b+1+len(q["drops"])))} | {f"H{a+i}" for i, h in enumerate(q["hand"],1) if (h[0],h[1][0]) in PAIRS}
for q in PH:
    late = CUST and q["name"] == "Final"
    F.CRIT = set() if CUST else crit(q["name"])
    new(q["name"]+" phase", f"{q['name']} Phase: 3"+("-Week Target, Half a Day Over Now, Likely 1.5 to 2.5 Days" if q["name"] == "Final" else " Weeks"), ("" if CUST else "Internal use   |   ")+f"Goal: {q['goal']}   |   3 weeks = 15 working days, weekends not counted   |   Durations and rounds are estimates")
    N = 16 if q["name"] == "Final" else 15
    tx = frame([(5*i,5*i+5,f"Week {i+1}") for i in range(3)], [(d,d+1,f"Day {d+1}") for d in range(N)], 0, N, q["ms"], range(1,N))
    if N > 15:
        box(tx(15), 9.8, tx(16)-tx(15), .27, text="Over", font_pt=12, bold=True, fill=HOT, line="#FFFFFF", text_color="#FFFFFF", text_margin=(0,0), name="Over 3 weeks")
        box(tx(15)-.015, YTOP-RH*10, .03, RH*10, fill=HOT, line="none", name="3-week target")
    if q["name"] == "Final": q["T"]["lfix"] = q["T"]["lfix"][:3]+("IR fix =\nECO rd 3",)
    rows[q["name"]] = chart(q["T"], q["links"], q["hand"], q["reps"], tx, .18, "Day ", q["start"], q["drops"], q["reject"], q["tags"])
    if True:
        for dx, t in ((1.35,"R10"),(.89,"R14"),(.43,"R15")): risk(tx(q["T"]["cr1"][2])-dx, YTOP-RH*10, t)
    for k, (r, a, b, t) in q["T"].items():
        for k2, (r2, a2, b2, t2) in q["T"].items():
            if k < k2 and r == r2 and a < b2 and a2 < b: print("OVERLAP", q["name"], k, k2)
    if q["name"] == "Final": t = tx(15); box(t-.1, YTOP-RH*5.9-.13, tx(16)-t+.1, .26, text="0.5 day late", font_pt=12, bold=True, fill=HOT, line="none", text_color="#FFFFFF", text_margin=(0,0), name="Late")
    legend((OVERNOTE+" 3 h: fill, merge, extract." if late else "P&R: 24 hours, run overnight, plus about a day of checks. xN fits: rounds there is time for. The IR loop starts from the routed layout, before timing ECO. R: see Risks.") if CUST else "P&R: 24 hours, run overnight, plus about a day of checks. xN fits: rounds there is time for. The IR loop starts from the routed layout, before timing ECO. R: see Risk details."+(" 3 h: fill, merge, extract." if q["name"] == "Final" else ""), True, not CUST)
# ---------- risks
FT = PH[2]["T"]; ln = lambda k: FT[k][2]-FT[k][1]
rd = ln("teco")/4; rr, mg, cu = ln("fin"), ln("gds"), ln("cr2"); pr = ln("pnr")/2
new("Risks", "Final Is at Least Half a Day Late, Likely 1.5 to 2.5 Days", "Internal use. Days late = time to redo the work at the durations in this plan, plus the half day Final is already over. All are estimates. R4, R6, R7 and R9: see Risk details.")
for i, (big, small) in enumerate((("1.5 to 2.5","days late, likely, in Final:\nnew vectors or FE-BE waits"),("45 days","in one chain: any late\nphase moves tapeout"),("1 round","of the IR loop at most\nfits in each phase"))):
    x = .35+5.5*i; box(x, 8.95, 5.3, .95, fill="#FBE3E0", line="none", name="Key number"); label(x+.1, 8.95, 2.4, .95, big, 30, bold=True, text_color=VHOT); label(x+2.5, 8.95, 2.75, .95, small, 14, text_align=0)
BX, PER = 6.5, .3
for x, t in ((.35,"What could go wrong"),(BX,"Days late"),(12.2,"What we need to avoid it")): label(x, 8.5, 4.4, .34, t, 14, bold=True, text_align=0, text_margin=(0,0))
BARS = [("R12","New vectors needed for the IR recheck","Very likely: new SDF and simulation, 1.5 days",1,0,"Vectors chosen in Stable, re-run scripted"),
 ("R1","RTL bug found late in Final","Spare-cell ECO +4; a full rebuild grows with the day found",3.5,13.5,"RTL tested in Stable, then frozen"),
 ("R11","Dynamic IR needs more than one round","4.5 days a round, or 6 with new vectors",4,7,"IR clean on v0.9 in Stable"),
 ("R15","Customer changes skew boundary conditions","One more P&R round, more after ECO starts",pr,pr+ln("teco"),"Last day: clock side by Stable review, I/O Final day 6"),
 ("R14","Customer changes timing margins","Uncertainty or derates: ECO round, or signoff again",rd,rd+mg+rr+cu,"Agreed last day for changes: Final day 9"),
 ("R13","DFT coverage needs an RTL change in Final","ECO adds 2 days; full rebuild adds 6 or more",2,6,"Trial coverage check in Stable; later fixes by ECO"),
 ("R16","FE and BE wait on each other in timing ECO","8 handoffs; a missed evening launch loses a night",1,2,"Same-hour handoff, evening cover"),
 ("R8","Final timing misses the agreed limit","ECO round, merge, full signoff, review again",rd+mg+rr+cu,0,"Clock, I/O skew and slack limits by kickoff"),
 ("R10","Work must wait for customer replies","1 day for each of 6 rounds in Final (15 in all)",1,6,"Round reviews do not stop work"),
 ("R3","Full signoff, gate or DFT sim fails","ECO round, merge, full signoff again",rd+mg+rr,0,"Machines and licenses held to day 13.5"),
 ("R2","P&R of RTL v1.0 misses skew or timing","Stable runs v0.9 and a CTS trial of v1.0: one more round",pr,pr+ln("teco"),"v1.0 placement / CTS trial in Stable (not full P&R)"),
 ("R5","RTL, SDC or DFT IP RTL arrives late","One more day for each day late",1,0,"Releases gated on regression and lint")]
fm = lambda v: f"{int(v*10+.5)/10:.1f}".rstrip("0").rstrip(".")      # rounds half up
for i, (r, t, why, lo, hi, ask) in enumerate(BARS):
    lo, hi = lo+.5, hi and hi+.5
    y = 8.22-.545*i; box(.35, y-.265, 16.3, .51, fill="#F6F7F9", line="none", name="Row"); risk(.7, y, r)
    label(1.05, y-.04, 5.4, .3, t, 13, bold=True, text_align=0, text_margin=(0,0)); label(1.05, y-.27, 5.4, .24, why, 11, text_align=0, text_color="#444444", text_margin=(0,0))
    box(BX, y-.18, lo*PER, .36, fill=HOT, line="none", name="Slip")
    if hi: box(BX+lo*PER, y-.18, (hi-lo)*PER, .36, fill="#F4A79E", line="none", name="Possible slip")
    label(BX+max(lo,hi)*PER+.05, y-.18, 1.4, .36, f"+{fm(lo)}"+(f" to {fm(hi)}" if hi else ""), 15, bold=True, text_align=0, text_color=VHOT)
    label(12.2, y-.265, 4.4, .51, ask, 13, text_align=0, text_margin=(0,0))
label(.35, 1.45, 16.3, .5, ("Under discussion: two weekend days in Final. " if CUST else "Decision needed: approve two weekend days in Final. ")+"\nNew vectors (R12) and FE-BE waits (R16) run in parallel: the slip is the larger, not the sum. Two days cover the half day plus either, up to 1.5 days.", 12.5, bold=True, text_align=0, text_margin=(0,0))
new("IR loop", "With New Vectors, Even One IR Round Does Not Fit in Final", "Internal use. Estimates. New vectors mean a new SDF and simulation before step 5. The loop starts before timing ECO, so results are rechecked on the final layout.")
NXT = [("1. SDF from the routed layout","BE","SDF and netlist to RTL",.5),("2. Post-layout simulation","RTL","Vectors (VCD) to BE",1),("3. Dynamic IR analysis","BE","IR problem areas to P&R",1),("4. P&R fix","BE","Fixed layout to IR check",1),("5. IR recheck","BE","Pass, or start again at step 1",1)]
ST, at, R = (8.5, 6.5, 6), 0, []
for s, o, h, d in NXT:
    R.append(([s,o,h,fm(d)]+[f"Day {fm(t+at)} to {fm(t+at+d)}" for t in ST], ["#FFFFFF",TINT[o]]+["#FFFFFF"]*5, [INK,COL[o]]+[INK]*5, False)); at += d
END = (15, 15, 15.5)
for v in (["One full round","BE, RTL","",fm(at)]+[f"Ends day {fm(t+at)}" for t in ST], ["If vectors stay the same: rounds that fit","","","","1","1","1"], ["R12: if vectors change (very likely)","RTL, BE","New SDF and vectors",f"+{fm(1.5)}","Ends day 14.5: inside the phase, but after the review starts","Ends day 12.5: fits","Tapeout day 16.5: 1.5 days late"], ["R11: if a second round is needed, same vectors","","",f"+{fm(at)}","Ends day 17.5: 2.5 days past the phase","Ends day 15.5: 0.5 day past the phase","Tapeout day 19.5: 4.5 days late"], ["R11 + R12: second round, new vectors both times","","","+7.5","Ends day 20.5: 5.5 days past the phase","Ends day 18.5: 3.5 days past the phase","Tapeout day 22.5: 7.5 days late"]):
    hot = RED if v[0].startswith("R1") else AMB; R.append((v, [hot]*7, [INK]*7, True))
table([("Step",3.5),("Owner",1.2),("Hands over",3.2),("Days",1.0),("Initial",2.45),("Stable",2.45),("Final",2.5)], R, .62)
new("Risk details", "Risk Details", "Internal use. Owners and dates are suggestions. Days are working days of the phase named.")
RD = [("R1","High","RTL bug after Stable","A rebuild restarts at logic opt, so the slip is about the day it is found","Test and freeze RTL in Stable; spare cells placed during P&R","Spare-cell ECO (about +4); full rebuild if that is not enough","RTL lead","Final day 6"),
 ("R2","High","P&R of RTL v1.0 misses skew or timing","First full P&R of v1.0 is in Final; a change or a crashed run costs 24 h plus a day of checks","Placement / CTS trial of v1.0 in Stable; only the 4-week plan runs full P&R of v1.0","Agree which clocks or I/O channels can be relaxed","FE, BE leads","Final day 6"),
 ("R3","High","Full signoff, gate or DFT sim fails","2 days cover every check on the final layout, with no time to fix","Hold machines and licenses; trial fill in Stable","Move tapeout, or waive in writing","FE, BE leads","Final day 13.5"),
 ("R4","High","Timing ECO rounds","4 rounds in 5 days: 3 timing, 1 IR fix; fails if a round takes over 1.25 days","Overnight multi-corner STA, scripted launches, evening relaunch cover","Waive non-timing violations","FE, BE leads","Final day 9"),
 ("R5","High","Phase inputs late","RTL, SDC and DFT IP RTL all feed logic opt on day 1","Releases gated on regression, lint and trial synthesis","Start on the last good release","RTL, DFT leads","Stable day 13.5"),
 ("R6","Low","Wrong macro list","Floorplan restarts; Initial has about half a day of slack","Macro list and areas before kickoff","Use an area estimate","RTL lead","Initial day 1.5"),
 ("R7","Medium","Scan rule error after logic opt","Logic opt, stitch, P&R in a row; P&R starts before LEC passes, so a fail loses 24 h","Check scan rules on the DFT IP RTL before each phase","Fix rules, repeat both steps","DFT lead","Final day 2"),
 ("R8","High","Timing limit missed","Found at the last review; needs ECO, merge, signoff, review","Agree skew and slack limits; compare at every phase exit","Re-run signoff and SDF / DFT sims; later date or waiver","Project lead","Kickoff"),
 ("R9","Medium","DRC or static EM / IR not clean","BE runs ECO, IR fix and DRC / EM / IR at once on days 6 to 11; staffing and machines to confirm","Track counts from Initial; name one owner","Waive with foundry agreement","BE lead","Final day 9"),
 ("R10","High","Customer replies stop work","15 round reviews have no waiting time in the plan","Reviews are for information; only phase ends stop work","One blocking review per phase","Project lead","Kickoff"),
 ("R11","High","Dynamic IR drop","Each round takes 4.5 days, or 6 with new vectors","Fix the power grid in Initial and Stable; agree peak-power tests early","Waive small IR misses, or move tapeout","RTL, BE leads","Final day 9.5"),
 ("R12","High","New IR vectors","Very likely: P&R fix means a new SDF and simulation (1.5 days)","Choose peak-power vectors in Stable; script the re-run","Use the two weekend days","RTL, BE leads","Stable day 13.5"),
 ("R13","High","DFT coverage too low","Stable checks a trial netlist only; the real one is known on Final day 6","Trial coverage check before RTL freeze; fixes found after Stable day 13 go into Final as ECO","Add test points by ECO, or accept lower coverage","DFT, RTL leads","Stable day 14.25"),
 ("R14","High","Customer changes timing margins","New clock uncertainty or derates affect every path, so STA and ECO run again","Agree expected changes at the Stable review; last day for changes: Final day 9","FE updates SDC; fix only new violations, or move tapeout","FE lead","Stable day 12"),
 ("R15","High","Customer changes skew conditions","New boundary conditions change the skew paths; may need CTS or P&R again","Last day: clock-tree conditions by the Stable review, I/O conditions by Final day 6","I/O: ECO first. Clock side: CTS and P&R again","FE, BE leads","Stable day 12"),
 ("R16","High","FE and BE handoffs in timing ECO","Each round goes BE to FE for STA, then back with the ECO script: 8 handoffs in Final","Scripted STA start when SPEF lands; FE and BE cover evenings","Start the next STA on unfinished corners","FE, BE leads","Stable day 13.5")]
DAYS = {r: f"+{fm(lo+.5)}"+(f" to {fm(hi+.5)}" if hi else "") for r, _, _, lo, hi, _ in BARS}
DAYS.update(R4=f"+{fm(rd)} a round, plus the 0.5", R5="+1.5 or more", R6="0.5 to 1, in Initial", R7="+2.5", R9=f"+{fm(rd)}, plus the 0.5")
RD = [x[:4]+(DAYS[x[0]],)+x[4:] for x in RD]
LV = {"High":RED,"Medium":AMB,"Low":GRN}
table([("ID",.75),("Level",1.05),("Risk",1.9),("Why",3.2),("Days late",1.35),("How to avoid it",3.15),("If it happens",2.2),("Owner",1.3),("Decide by",1.4)], [(list(x), [YEL,LV[x[1]]]+["#FFFFFF"]*7, [INK]*9, False) for x in RD[:8]], .75)
new("Risk details 2", "Risk Details (continued)", "Internal use. Owners and dates are suggestions. Days are working days of the phase named.")
table([("ID",.75),("Level",1.05),("Risk",1.9),("Why",3.2),("Days late",1.35),("How to avoid it",3.15),("If it happens",2.2),("Owner",1.3),("Decide by",1.4)], [(list(x), [YEL,LV[x[1]]]+["#FFFFFF"]*7, [INK]*9, False) for x in RD[8:]], .75)
new("Customer reviews", "Customer Timing Reviews", "15 round and 3 phase reviews. Day 12 = chart column Day 12. No reply to a round review in 1 day = no comment. Phase releases wait for a written OK. To agree by kickoff.")
table([("Review",2.6),("When",3.0),("What you receive",3.6),("Reply",2.2),("What the reply means",2.5),("If not OK",2.4)], [(list(x), ["#FFFFFF"]*6, [INK]*6, False) for x in [
 ("Targets","By kickoff (Initial day 0)","You send us: clock uncertainty, derates, skew limits and skew boundary conditions","Before kickoff","We design to these limits","Late targets delay the start"),
 ("Initial and Stable rounds","Initial 4 times (Days 7 to 11), Stable 5 times (Days 5 to 11)","One-page timing, clock and I/O skew summary","Within 1 day; silence = no comment","Comments, new margins or skew conditions: FE updates SDC","Fixed in the next round; work continues"),
 ("Final rounds","Final 6 times (Days 5 to 11): a named reviewer daily","One-page timing, clock and I/O skew summary","Within 1 day; silence = no comment","Comments, new margins or skew conditions: FE updates SDC","Margin change: about 1 to 5 more days. Skew: about 2 to 7"),
 ("Last day for changes","Stable Day 12; Final Day 6 and Day 9","Proposed, to agree at kickoff","","Clock-tree skew: Stable review. I/O skew: Final Day 6. Margins: Final Day 9","Later changes cost the days on the Risks page (R14, R15)"),
 ("Initial phase review","Initial Day 12","Trial timing, clock and I/O skew report","1 day, in writing","OK to start Stable; not final acceptance","Fix goes into the Stable plan"),
 ("Stable phase review","Stable Day 12","Trial timing, clock and I/O skew, before settings are locked","1 day, in writing","OK to start Final; tell us any margin or skew changes expected in Final","Final waits for a written agreement: one day later for each day"),
 ("Final acceptance","Final Day 14 afternoon to Day 15 morning","Signoff timing, clock and I/O skew, all corners","1 day, in writing","Timing is accepted","Adds about 5 days, or a waiver")]], .8)
label(.35, 2.2, 16.3, 1.5, "Plan: three phases of 3 weeks (45 working days). Final is half a day over today and likely 1.5 to 2.5 days over, mainly from new IR vectors. All times are estimates.\nSignoff timing to you: about working day 44 after kickoff. Tapeout: about day 45.5, likely day 47 to 48.\nFrom you: targets by kickoff, replies within 1 working day, a named reviewer daily in Final Days 5 to 11.\nAny layout change after Final acceptance means timing and skew are reviewed again (about 1 day).", 13, text_align=0, valign=0, text_margin=(0,0), name="Terms")
new("Scorecard", "Timing Scorecard", "The same eight measures in every phase. Limits to be agreed by kickoff. Actual results replace the gate text after each review. IR drop and coverage results follow by day 15.")
tb = "To be agreed"
table([("Measure",5.1),("Target",2.8),("Initial review (Day 12)",2.8),("Stable review (Day 12)",2.8),("Final report (Day 14)",2.8)], [([m, t, "Reported; gap to target known", "Within agreed margin of target", "Must meet target"], ["#FFFFFF", AMB if t == tb else "#FFFFFF", AMB, AMB, "#FFFFFF"], [INK]*5, False) for m, t in (("Worst clock skew, per clock",tb),("Worst input skew, within and across channels",tb),("Worst output skew, within and across channels",tb),("Worst setup slack, all corners and modes",tb),("Worst hold slack, all corners and modes",tb),("Timing violations left","0 (waivers in writing)"),("Worst dynamic IR drop, with vectors",tb),("DFT test coverage",tb))]
  +[(["Terms",d,"","",""], ["#F6F7F9"]*5, [INK]*5, False) for d in ()], .6)
label(.35, 1.45, 16.3, 3.3, "If Stable misses an agreed limit, Final starts only after the customer and project lead agree in writing.\nModes: functional, scan shift / capture and JTAG (TCK); skew and hold are checked in every mode\nCTS: clock tree synthesis   |   Clock skew: difference in clock arrival time between registers on the same clock\nInput / output skew: spread of arrival times across the signals of a multi-channel interface\nECO: small late design fix   |   LEC: check that two netlists match (RTL + DFT IP against the scan-stitched netlist, scan off)\nSDF: delays from the layout, used in simulation   |   SPEF: wire resistance and capacitance   |   SDC: timing constraints\nATPG: test pattern generation   |   ANT: antenna rule check   |   EM / IR: current and voltage-drop check\nDynamic IR drop: voltage drop under real simulation activity (VCD)   |   Corner: one combination of process, voltage and temperature\nRTL: design source code   |   FE: front-end team (synthesis, timing)   |   BE: back-end team (layout)   |   DFT: design for test   |   P&R: place and route\nSTA / SI: timing and crosstalk analysis   |   DRC / LVS: layout checks   |   CDC / RDC: clock and reset crossing checks   |   Derate: timing safety factor\nPDK: foundry process kit   |   GDS: layout file   |   JTAG: test access port   |   FP: floorplan   |   VCD: simulation activity file   |   Func. ECO: RTL bug fix after freeze\nOpt netlist: netlist after BE logic optimization   |   Scan SDC: test-mode timing constraints   |   Go / stop: P&R starts, kept only if LEC passes   |   xN: N rounds", 12, text_align=0, text_margin=(0,0), name="Terms")
for q in rows:
    F.CRIT = crit(q)
    for k in (0, 1):
        new(f"Handoffs {q}"+(" 2" if k else ""), f"Team Handoffs: {q}"+(" (continued)" if k else ""), "Day 8 = the end of chart column Day 8. Slack = needed minus ready. Orange ID: critical, numbered on the chart. Yellow: no slack. Red: arrives after the receiving task starts.")
        hand_table([r for r in rows[q] if (int(r[0][1:]) > (int(rows[q][-1][0][1:])+1)//2) == bool(k)], "Day ", .38)
F.TRIM.add("Risks")
if CUST:
    keep = ["Risks","IR loop","Initial phase","Stable phase","Final phase","Customer reviews","Scorecard","Risk details","Risk details 2"]; F.pages[:] = [q for q in F.pages if q.name in keep]
    write(keep, sys.argv[1], "Three-Phase Implementation Plan"); sys.exit()
write(["Risks","IR loop","Initial phase","Stable phase","Final phase","Customer reviews","Scorecard","Risk details","Risk details 2"]+[f"Handoffs {q}{k}" for q in rows for k in ("", " 2")], sys.argv[1], "Three-Phase Implementation Plan")
