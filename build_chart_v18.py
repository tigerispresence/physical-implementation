"""RTL / FE / DFT / BE flow template (v18: connector lines rerouted so none runs along a loop frame or over a box) -> Visio + PowerPoint.
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python -B build_chart_v18.py <new file name, no extension>
Weeks and round counts are placeholders."""
import sys
if len(sys.argv) != 2: sys.exit(__doc__)
from flowlib_v11 import *
import flowlib_v11 as F
F.OWN.update(lsim="RTL", vec2="RTL")
T = {"tb":(0,5,8.5,"Verif. plan,\ntestbench"),"sim":(0,9.5,20,"RTL simulation / coverage closure"),"gls":(0,32,34.5,"Gate\nsim"),"sdf":(0,40.9,43.3,"SDF sim\n(interim)"),"sdf2":(0,47.7,50.1,"SDF sim\n(final)"),
 "spec":(1,0,4,"Spec, micro-\narchitecture"),"rtl":(1,5,12,"RTL coding"),"lint":(1,13,16,"Lint / CDC\n/ RDC"),"fix":(1,17,20,"RTL fix"),"feco":(1,32,34.5,"Func.\nECO"),
 "sdc":(2,6,11,"SDC draft\n+ I/O skew"),"tsyn":(2,13,16,"Trial\nsynthesis"),"fsdc":(2,22.8,25.2,"Final\nSDC"),"lec":(2,32,33.8,"LEC"),"eco":(2,35.2,36.9,"ECO\nnet"),"rst":(3,37.1,38.9,"Re-\nstitch"),
 "darch":(3,6,11,"DFT architecture"),"dins":(3,17,20,"DFT IP\nRTL"),"stitch":(3,29,31.4,"Scan\nstitch"),"atpg":(3,32,37,"ATPG + JTAG\ncheck"),"atpg2":(3,39.1,40.7,"New\npatt."),"dsim":(3,40.9,43.3,"DFT sim\n(interim)"),"dsim2":(3,47.7,51.7,"Pattern check,\nDFT sim"),
 "pdk":(4,5,11,"PDK / library setup"),"tfp":(4,17,19,"Trial\nFP"),"lsdf":(8,38.2,39.7,"SDF"),"lsim":(8,39.7,41.2,"Sim"),"lir":(8,41.2,42.8,"IR"),"lfix":(8,42.8,44.4,"Fix"),"lir2":(8,44.4,46,"IR"),"vec2":(8,47.7,49.4,"Final\nsim"),"ir2":(8,49.7,51.2,"IR"),"ffp":(4,29,31.4,"FP, CTS\nplan"),
 "tpr":(5,19.6,22,"Trial\nP&R"),"lopt":(5,26,28.4,"Logic\nopt"),"pnr":(5,32,37.6,"Place, CTS, route-opt\n(24 h per run)"),"teco":(5,38.2,46,"Run ECO script,\nfix IR"),
 "sk":(6,32.8,37.6,"Skew: clock + I/O,\neach P&R step"),"sta":(6,38.2,46,"STA (+ scan), skew,\nECO script"),"fin":(6,47.7,49.9,"Final\nSTA"),
 "pv":(7,39,46,"DRC / LVS\n/ ANT"),"gds":(7,46.35,47.5,"3 h"),"pvs":(7,47.7,49.9,"PV, EM\n/ IR"),"tap":(7,53.9,55.8,"Tape-\nout"),
 "targets":(9,0,4,"Timing, I/O +\nclock skew"),"cr1":(9,22.8,25.2,"Trial\nreview"),"cr2":(9,34,46,"Customer reviews each round"),"cr3":(9,51.8,53.4,"Final\nOK?")}
links=[("spec","rtl"),("spec","tb"),("tb","sim"),("rtl","lint"),("lint","fix"),("sdc","tsyn"),("darch","dins"),("stitch","atpg"),("rst","atpg2"),("atpg2","dsim"),("pdk","tfp"),("tfp","tpr"),("lopt","ffp"),("ffp","pnr",{"into":1,"e":32.9}),("gls","feco",{"v":1}),("lec","eco"),
 ("pnr","teco"),("sk","sta"),("pnr","pv",{"e":37.79}),("pv","gds"),("gds","pvs"),("pvs","tap"),("pnr","lsdf",{"e":37.79}),("lir","lfix"),("lfix","lir2"),("lir2","gds",{"into":1,"e":46.92}),("ir2","tap",{"e":53.85})]
H_ = [("spec",["sdc","darch"],2,"Spec","Design spec, clock / reset list, DFT needs",{"e":4.3},"Clock and reset list reviewed"),
 ("spec",["pdk"],4,"Macro list","IP and macro list, area and I/O estimate",{"e":4.3,"l":(-.06,0)},"All macros named with sizes"),
 ("targets",["sdc"],9,"Targets","Timing margins, skew limits and conditions",{"e":4.8},"Skew limit for every clock and I/O channel"),
 ("rtl",["tsyn"],2,"RTL","RTL v0.5 and file list",{"e":12.5},"Compiles, no black boxes"),
 ("tsyn",["fix"],2,"QoR","Trial synthesis timing / area report",{"e":16.4},"Worst paths listed per block"),
 ("tsyn",["tfp"],3,"Netlist","Netlist v0.5, SDC v0.5",{"e":16.4},"Links cleanly, all clocks defined"),
 ("tpr",["fsdc"],4,"Report","Trial P&R timing and congestion report",{"e":22.3},"Covers every critical block"),
 ("tpr",["cr1"],9,"Report","Trial timing, clock + I/O skew report",{"e":22.3,"from":"FE"},"All worst paths, clocks and I/O channels"),
 ("fix",["lopt"],2,"RTL v1.0","RTL v1.0 (frozen), waivers",{"e":25.6},"Lint / CDC clean, simulation coverage goal met"),
 ("dins",["lopt"],4.5,"DFT IP","DFT IP RTL (JTAG, scan IP)",{"e":25.6,"l":(-.24,0)},"Compiles with the design RTL"),
 ("fsdc",["lopt"],3,"SDC v1.0","SDC v1.0: functional, scan, I/O skew",{"e":25.6},"SDC checks clean"),
 ("cr1",["lopt"],9,"Trial OK","Customer comments on trial timing",{"e":25.6},"Comments answered"),
 ("lopt",["stitch"],4,"Opt","Logic-opt netlist for scan stitching",{"e":28.7,"l":(-.06,.24)},"No black boxes, DFT IP included"),
 ("stitch",["pnr"],4,"Scan","Scan-stitched netlist, scan DEF",{"l":(.24,-.2),"e":31.52},"Scan rules clean, chains traced"),
 ("stitch",["lec"],3,"SDC","Scan shift / capture constraints",{"e":31.52,"l":(-.1,0)},"Covers shift and capture"),
 ("stitch",["gls"],2,"Netlist","Scan-stitched netlist",{"e":31.52,"l":(-.1,0)},"LEC pass before results are used"),
 ("sk",["cr2"],7.5,"Reports","Timing, clock + I/O skew, each round",{"path":(33.6,YTOP-RH*8.85,34.3),"l":(-.24,0),"kind":"round","ready":34},"Same report format every round"),
 ("cr2",["sk"],7.5,"Margins","Customer changes: uncertainty, derates, skew conditions",{"l":(-.06,-.25),"v":1,"x":36.7,"kind":"round","ready":35},"FE updates SDC; approved in writing"),
 ("pnr",["sk"],6,"SPEF","Netlist and SPEF out, skew result back",{"v":1,"both":1,"x":33.8,"l":(.07,0),"kind":"round","ready":33},"All corners extracted"),
 ("teco",["sta"],6,"SPEF","Netlist and SPEF, each ECO round",{"v":1,"x":43.85,"bx":-.27,"l":(.07,0),"kind":"round","ready":39.8},"All corners extracted"),
 ("sta",["teco"],6,"ECO","Timing ECO script, each ECO round",{"v":1,"x":40.2,"bx":-.27,"l":(.07,0),"kind":"round","ready":38.8},"Script tested on the latest database"),
 ("sta",["gds"],7,"","Timing is clean",{"into":1,"e":46.92},"All corners and test modes clean, I/O skew met"),
 ("gds",["fin"],7,"","Final netlist and SPEF",{},"Extracted from the merged layout"),
 ("feco",["eco"],2,"Patch","RTL patch and list of ECO changes",{"e":34.85},"Re-simulated and approved"),
 ("atpg",["feco"],3,"Coverage","Test coverage report, RTL changes needed",{"v":1,"x":33.75,"l":(.215,0),"kind":"round","ready":34.2},"Coverage target agreed"),
 ("eco",["rst"],3,"","ECO netlist for re-stitch",{"into":1,"e":38.0},"LEC pass"),
 ("rst",["teco"],4.5,"ECO","Re-stitched ECO netlist, scan DEF",{"v":1,"x":38.4,"l":(-.24,0),"also":["atpg2"],"ready":38.9},"All chains traced, LEC pass"),
 ("teco",["sdf"],2,"SDF","Netlist and SDF after ECO round 1",{"path":(43.8,YTOP-RH*1.4,42.1),"ready":40.7},"All corners, no annotation errors"),
 ("teco",["dsim"],4,"SDF","Netlist and SDF after ECO round 1",{"l":(-.06,-.2),"v":1,"x":41.2,"ready":40.7},"Shift and capture corners covered"),
 ("lsdf",["lsim"],9,"","Netlist and SDF, for IR vectors",{},"All corners, no annotation errors"),
 ("lsim",["lir"],9,"","Simulation vectors (VCD)",{},"Covers peak-power activity"),
 ("gds",["sdf2","vec2"],2,"SDF","Final netlist and SDF",{"e":47.6},"Extracted from the merged layout"),
 ("gds",["dsim2"],4,"SDF","Final netlist and SDF",{"e":47.6},"Extracted from the merged layout"),
 ("vec2",["ir2"],8,"","Simulation vectors (VCD), final layout",{"l":(.24,0)},"Covers peak-power activity"),
 ("fin",["cr3"],9,"Report","Signoff timing, clock + I/O skew",{"e":51.5,"l":(-.24,0)},"No violations in any mode, clock + I/O skew met"),
 ("sdf2",["tap"],2,"Sim OK","Gate simulation signoff",{"e":53.5},"All tests pass"),
 ("dsim2",["tap"],4,"DFT OK","DFT signoff: chains, patterns, JTAG, SDF simulation",{"e":53.5},"Chains, patterns, JTAG and SDF sims pass"),
 ("cr3",["tap"],9,"OK","Customer acceptance in writing",{"e":53.7},"Approval in writing")]
PAIRS = {("rst","teco"),("lopt","stitch"),("stitch","pnr"),("sk","cr2"),("cr2","sk"),("feco","eco"),("atpg","feco"),("lsdf","lsim"),("lsim","lir"),("gds","sdf2"),("vec2","ir2"),("fin","cr3"),("cr3","tap"),("teco","sta"),("sta","teco")}
F.CRIT = {f"H{i}" for i, h in enumerate(H_, 1) if (h[0],h[1][0]) in PAIRS}
REPS=[(10,9.5,20,0,0,0,"top"),(10,13,20,1,1,0,"bottom"),(3,13,16,2,2,0,"left"),(2,17,22,4,5,0,"left"),(2,32,37.6,0,2,0,"top"),(8,32,37.6,5,6,0,"left"),(5,38.2,46,5,6,1,"bottom"),(4,39,46,7,7,0,"left"),(2,40.9,43.3,0,0,0,"top"),(2,40.9,43.3,3,3,0,"bottom"),(3,38.2,46,8,8,1,"top"),(2,32,38.9,1,3,1,"top"),(13,34,46,9,9,1,"left")]
new("Flow", "RTL / FE / DFT / BE Implementation Flow", "Project: <name>   |   Process: <node>   |   One P&R run = 24 hours   |   All weeks are placeholders, counted from kickoff (W0)")
tx = frame([(m,m+4,f"Month {m//4+1}") for m in range(0,56,4)], [(m,m+4,f"W{m}") for m in range(0,56,4)], 0, 56, [(0,"Kickoff"),(12,"RTL v0.5"),(20,"RTL freeze"),(31.4,"Scan netlist"),(37.6,"Route done"),(46,"ECO cut-off"),(51.7,"Signoff done"),(55.8,"Tapeout")], range(4,56,4))
rows = chart(T, links, [h[:6] for h in H_], REPS, tx, .07, "W", reject=("cr3","teco",52.6,48.2,5.2))
0 and label(tx(47.55)+.03, YTOP-RH*7.5-.2, .6, .4, "Merge,\nextract", 9.5, bold=True, text_align=0, text_color=COL["BE"], text_margin=(.02,0))
checks = {f"H{i}": h[6] for i, h in enumerate(H_, 1)}
legend("IR loop: SDF, sim, dynamic IR, P&R fix, IR recheck (often needs new SDF and vectors). H: critical handoffs (all are on the Handoffs pages). xN: see Iterations page. 3 h: fill, merge, extract.", False)
sub = "Slack = needed minus ready, in weeks. Orange ID: critical, numbered on the chart. Yellow: no slack. Red: arrives after the receiving task starts. Weeks are placeholders."
for i in range(4):
    new(f"Handoffs {i+1}", "Team Handoffs"+(" (continued)" if i else ""), sub); hand_table([r for r in rows if (int(r[0][1:])-1)//10 == i], "W", .52, checks)
new("Iterations", "Repeating Work", "Days per round = working days in the window divided by rounds. Rounds and weeks are placeholders. Pink: critical loop.")
IT = [("RTL bug fix (sim and lint share x10)",10,"RTL","Simulate, fix RTL, re-run regression","Failing test, coverage gap, lint or CDC issue","Coverage met, lint / CDC clean",9.5,20),
 ("Trial synthesis",3,"FE, RTL","Synthesize, adjust RTL / SDC","Timing miss, SDC change","Good enough for trial P&R",13,16),
 ("Trial P&R",2,"BE, FE","Try floorplan and P&R, report to FE","Congestion, timing miss","Floorplan direction agreed",17,22),
 ("Functional ECO",2,"RTL, FE, DFT","Patch RTL, FE netlist, DFT re-stitch, LEC","Bug found after RTL freeze","No open bugs, LEC pass",32,37.6),
 ("DFT coverage fix",2,"DFT, RTL, FE","ATPG coverage check, RTL change, new netlist","Test coverage below target","Coverage target met",32,37.6),
 ("P&R + skew tuning",8,"BE, FE, Customer","Place, CTS, route-opt (24 h), clock + I/O skew check","Clock or I/O skew over limit, setup / hold miss","Skew met; clock tree frozen for ECO",32,37.6),
 ("Customer review",13,"Customer, FE, BE","Review timing, update SDC, rerun STA and ECO","New uncertainty, derates or skew conditions","Answered; margins can change to ECO cut-off",34,46),
 ("Timing ECO",5,"FE, BE","FE: STA and ECO script. BE: run it, route, extract","Any timing, I/O skew or SI violation","Clean in every corner",38.2,46),
 ("DRC / LVS fix",4,"BE","Fix layout, re-run DRC / LVS / ANT","Any rule violation","Clean or waived",39,46),
 ("Gate sim with SDF",2,"RTL","Re-run with updated SDF","Test failure, or new SDF","All tests pass",40.9,43.3),
 ("DFT sim with SDF",2,"DFT","Re-run patterns with updated SDF","Pattern failure, or new SDF","All patterns pass",40.9,43.3),
 ("SDF, sim, IR, fix loop",3,"RTL, BE","New SDF, simulation, IR analysis, P&R fix, IR recheck","IR drop over limit, or new vectors needed","IR drop met with vectors",38.2,46)]
table([("Work",2.2),("Rounds",.95),("Teams",1.6),("What repeats",3.5),("What starts another round",3.1),("Done when",2.2),("Weeks",1.45),("Days per round",1.3)],
 [([a,f"x{n}",t,w,y,d,f"W{s:g} to W{e:g}",f"{(e-s)*5/n:.1f}"], (["#FBD9D5"]*8 if a in ("Customer review","Timing ECO","DFT coverage fix","SDF, sim, IR, fix loop") else ["#FFFFFF"]*8), [INK]*8, False) for a,n,t,w,y,d,s,e in IT], .56)
write(["Flow","Handoffs 1","Handoffs 2","Handoffs 3","Handoffs 4","Iterations"], sys.argv[1], "RTL / FE / DFT / BE Implementation Flow")
