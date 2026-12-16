"""Final phase only, 4 weeks, no reserve days: the 3 reserve days of the 4-week plan (v4) go into the work -> Visio + PowerPoint.
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python -B build_final4w_v1.py <new file name, no extension>
Starts from the Final phase of build_4week_v4.py (which starts from build_3phase_v18.py). All durations are estimates except the 24-hour P&R run and the 3-hour fill, merge and extraction."""
import sys, os
if len(sys.argv) != 2: sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
if "flowlib_v11" not in sys.modules:
    import flowlib_v11
sys.modules["flowlib_v9"] = sys.modules["flowlib_v11"]       # newer line routing (template v18)
_src = open(os.path.join(here, "build_4week_v4.py")).read()
exec(_src.split("\nrows, N = {}, 20")[0], globals())
exec("RISKS = ["+_src.split("RISKS = [")[1].split("\nR4 = ")[0], globals())       # the 4-week plan's risk sizes
fm = lambda v: f"{int(v*10+.5)/10:.1f}".rstrip("0").rstrip(".")
N, q = 20, G["Final"]
# ---- the 3 reserve days go into the work: +1.5 ECO (one more round), +0.5 signoff, +0.5 customer acceptance, +0.5 tapeout package
at(q, sdf=(7.5,14), dsim=(7.5,13.5), teco=(6,14,"Run FE's ECO script (4 timing + 1 IR fix\nround): place, route, extract; clock tree frozen"), sta=(6,14), pv=(6.5,14), cr1=(4,14),
   gds=(14,14.5), vec2=(14.5,15.5), ir2=(15.5,17), sdf2=(14.5,17), pchk=(14.5,15.5), dsim2=(15.5,17), fin=(14.5,17), pvs=(14.5,17), cr2=(17,18.5), tap=(18.5,20))
M = {12.5:14, 13:14.5, 14:15.5, 15:17, 15.4:17.6, 15.8:18.2}
o = lambda d: {k: (M.get(v, v) if k in ("e","x","ready") else v) for k, v in d.items()}
q["links"] = [l[:2]+(o(l[2]),) if len(l) > 2 else l for l in q["links"]]
q["hand"] = [h[:5]+(o(h[5]),) if len(h) > 5 else h for h in q["hand"]]
# lines into the 3 h box come in from above and below, not along the ECO and DRC frame edges
q["links"] = [("lir2","gds",{"into":1,"e":14.25}) if l[:2] == ("lir2","gds") else l for l in q["links"]]
q["hand"] = [h[:5]+({"into":1,"e":14.25},) if h[:2] == ("sta",["gds"]) else h for h in q["hand"]]
q.update(reps=[(2,2,6,5,6,0,"left"),(5,6,14,5,6,1,"bottom"),(4,6.5,14,7,7,0,"left"),("1 + new vectors",6,12,8,8,1,"top"),("1 ECO fits",3,6,3,3,1,"mid"),(7,4,14,9,9,1,"left")], reject=("cr2","teco",17.9,14.8,5.22),
   ms=[(0,"RTL, SDC, DFT\nIP v1.0 in"),(2,"Scan netlist"),(6,"Route done"),(14,"ECO cut-off"),(17,"IR, DFT\nsignoff"),(18.5,"Customer\naccepts"),(20,"Tapeout")], end=20)
F.SETTLED.clear(); F.SETTLED.update({"R4","R9","R12"})
# ---- chart
F.CRIT = crit("Final")
new("Final phase", "Final Phase: 4 Weeks, No Reserve Days", "Internal use   |   Goal: signoff-clean tapeout on RTL v1.0, approved by the customer   |   20 working days, weekends not counted   |   No reserve: work fills all 20 days   |   Estimates")
tx = frame([(5*i,5*i+5,f"Week {i+1}") for i in range(4)], [(d,d+1,f"Day {d+1}") for d in range(N)], 0, N, q["ms"], range(1,N))
rows = chart(q["T"], q["links"], q["hand"], q["reps"], tx, GAP, "Day ", q["start"], q["drops"], q["reject"], q["tags"])
for dx, t in ((1.35,"R10"),(.89,"R14"),(.43,"R15")): risk(tx(q["T"]["cr1"][2])-dx, YTOP-RH*10, t)
for k, (r, a1, b1, t) in q["T"].items():
    for k2, (r2, a2, b2, t2) in q["T"].items():
        if k < k2 and r == r2 and a1 < b2 and a2 < b1: print("OVERLAP", k, k2)
legend("No reserve: any slip moves tapeout. R: risks of the 3-week plan (v18); green = covered by work in this plan, one at a time. xN: rounds there is time for. 3 h: fill, merge, extract.")
# ---- where the reserve went
new("Changes", "The 3 Reserve Days Now Go into ECO, Signoff, Review and Tapeout", "Internal use. Compared with the Final phase of the 4-week plan (v4), which ends on day 17 and keeps the last 3 days as reserve. Day 8 = the end of chart column Day 8. All are estimates.")
W = ["#FFFFFF"]*5
table([("Work",3.3),("4-week plan v4",3.4),("This plan",3.4),("Days",1.0),("What it buys",5.2)], [(v, f, [INK]*5, False) for v, f in [
 (["Timing ECO (FE STA, BE runs the script)","Day 6 to 12.5: 4 rounds (3 timing + 1 IR fix)","Day 6 to 14: 5 rounds (4 timing + 1 IR fix)","+1.5","One more timing ECO round. DRC / EM / IR (x4), customer round reviews (x7) and interim gate and DFT sim run on to day 14"], W),
 (["Final signoff: STA, DRC / LVS / EM / IR, gate and DFT sim with SDF","Day 13 to 15 (2 days)","Day 14.5 to 17 (2.5 days)","+0.5","Half a day for reruns inside signoff; final IR gets 1.5 days instead of 1"], W),
 (["Customer accepts timing","Day 15 to 16 (1 day)","Day 17 to 18.5 (1.5 days)","+0.5","More time for the customer's written acceptance"], W),
 (["Tapeout package","Day 16 to 17 (1 day)","Day 18.5 to 20 (1.5 days)","+0.5","Time to check and hand over the package"], W),
 (["Reserve","Day 17 to 20 (3 days)","None","-3","Nothing is left for surprises: any slip below moves tapeout"], ["#FBE3E0"]*5)]], .95)
# ---- what that does to the risks: Final only, each risk alone
EXTRA = 1.5                                        # the planned fifth ECO round
rk = [(r,n,max(0,c-3),max(0,d-3),max(0,c-EXTRA) if r in ("R4","R9") else c,max(0,d-EXTRA) if r in ("R4","R9") else d) for r,n,a,b,c,d,w in RISKS if r != "R6"]
span = lambda a, b: "Fits" if b < .15 else (f"+{fm(a)}" if a == b else f"{fm(a)} to {fm(b)}" if a else f"0 to {fm(b)}")
hot = lambda a, b: GRN if b < .15 else AMB if a < .05 else RED
new("Risks", "Without Reserve, Most Risks Move Tapeout Again", "Internal use. Days late at tapeout if that one risk happens. All are estimates. Risks one at a time; R6 is in Initial only. Green: fits. Yellow: late only if large. Red: late.")
NOTE = {"R12":"New vectors are in the plan","R16":"Handoff time is in the ECO window, but only up to 1.5 days","R4":"The fifth ECO round in the plan covers it (about an hour over)","R9":"The fifth ECO round covers it (R4 or R9, not both)",
        "R5":"No reserve: each day late moves tapeout","R7":"No reserve: logic opt and stitch again move tapeout","R3":"The extra half day helps only if the fix is small","R11":"A second IR round does not fit"}
table([("Risk",.7),("What happens",3.6),("Days late, v4 (3 reserve days)",2.9),("Days late, this plan",2.4),("Why",6.7)],
 [([r, n, span(a,b), span(c,d), NOTE.get(r, "Nothing absorbs it now")], ["#FFFFFF","#FFFFFF",hot(a,b),hot(c,d),"#FFFFFF"], [INK]*5, False) for r,n,a,b,c,d in rk], .43)
HP = []
for k in (0, 1):
    HP.append("Handoffs"+(" 2" if k else "")); new(HP[-1], "Team Handoffs: Final, 4 Weeks, No Reserve"+(" (continued)" if k else ""), "Internal use. Day 8 = the end of chart column Day 8. Slack = needed minus ready. Orange ID: critical, numbered on the chart. Yellow: no slack. Red: arrives after the receiving task starts.")
    hand_table([r for r in rows if (int(r[0][1:]) > (int(rows[-1][0][1:])+1)//2) == bool(k)], "Day ", .38)
write(["Final phase","Changes","Risks"]+HP, sys.argv[1], "Final Phase Four-Week Plan, No Reserve")
