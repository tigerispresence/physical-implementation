"""Three phases (Initial / Stable / Final), 4 weeks each, and which risks of the 3-week plan that settles -> Visio + PowerPoint.
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python -B build_4week_v4.py <new file name, no extension>
Starts from the tasks and handoffs in build_3phase_v18.py. All durations are estimates except the 24-hour P&R run and the 3-hour fill, merge and extraction."""
import sys, os
if len(sys.argv) != 2: sys.exit(__doc__)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_3phase_v18.py")).read().split("\nrows = {}")[0]
exec(src, globals())
F.OWN.update(lvec="RTL")
F.SETTLED.update({"R4","R5","R6","R7","R9","R12","R16"})
GAP, G = .12, {q["name"]: q for q in PH}
def loop4(t): return {"lsdf":(8,t,t+.5,"SDF"),"lsim":(8,t+.5,t+1.5,"Sim,\nvectors"),"lir":(8,t+1.5,t+2.5,"Dyn.\nIR"),"lfix":(8,t+2.5,t+3.5,"P&R\nfix"),"lsdf2":(8,t+3.5,t+4,"SDF"),"lvec":(8,t+4,t+5,"New\nvectors"),"lir2":(8,t+5,t+6,"IR\nrecheck")}
def move(q, m):           # new times for the arrows
    def o(d): return {k: (m.get(v, v) if k in ("e","x","ready") else v) for k, v in d.items()}
    q["links"] = [l[:2]+(o(l[2]),) if len(l) > 2 else l for l in q["links"] if l[:2] != ("lfix","lir2")]+[("lfix","lsdf2")]
    q["hand"] = [h[:5]+(o(h[5]),) if len(h) > 5 else h for h in q["hand"]]
    i = next(i for i, h in enumerate(q["hand"]) if h[0] == "lsim")
    q["hand"][i+1:i+1] = [("lsdf2",["lvec"],9,"","Netlist and new SDF"),("lvec",["lir2"],9,"","New simulation vectors (VCD)")]
def at(q, **k):           # new times (and text) for tasks
    for key, v in k.items():
        r, a, b, t = q["T"][key]; q["T"][key] = (r, v[0], v[1], v[2] if len(v) > 2 else t)
# ---- Initial
q = G["Initial"]; move(q, {8.6:10.85, 10.05:12.75, 8.5:10.5, 9.5:11.3, 6.3:6.6, 7.5:9.3, 13.5:17, 11:14, 11.5:14.5, 14.25:17.5}); q["T"].update(loop4(10.5))
at(q, sdf=(12,14.5), rtl=(4,10), fix=(10,14.5), sdc=(10,11), atpg=(5,10), atpg2=(10,11), dsim=(12,14.5), ffp=(2,3,"FP,\nports"), ctsp=(3,4,"CTS, I/O\nskew"), pnr=(4,10), teco=(10,14), sk=(4.5,10), sta=(10,14),
   rev=(17,18.5), pv=(10.5,14), gds=(15,16.5), cr1=(6,14), cr2=(14,15), reg=(15.5,17.5), chk=(14.5,15.5,"Sim, DFT\nfixes"), drop=(17.5,18.5), tsyn2=(15.5,16.5), sdrop=(17.5,18.5), dchk=(16.5,17.5,"Cover.\ncheck"), ddrop=(17.5,18.5), ctst=(14.5,16.5), bdrop=(16.5,18.5))
q.update(reps=[(2,2,4,0,1,0,"top"),(3,4,10,5,6,0,"left"),(3,10,14,5,6,1,"bottom"),(2,10.5,14,7,7,0,"left"),("1 + new vectors",10.5,16.5,8,8,1,"top"),("1 fits",14.5,17.5,1,3,1,"bottom"),(6,6,14,9,9,1,"left")],
   ms=[(0,"RTL v0.5 and\ntargets in"),(4,"Scan netlist"),(10,"Route done"),(15,"Customer\nreview done"),(18.5,"Initial done")], end=18.5, goal="Prove the floorplan, clock tree, I/O paths and flow; three P&R rounds instead of two")
# ---- Stable: P&R of v0.9, then RTL v1.0 through logic opt, scan and P&R
del G["Stable"]["tags"]["bdrop"]
q = G["Stable"]; move(q, {6.0:5.95, 4.8:4.6, 8.6:9.1, 14.1:16.9, 14.5:16.5, 13.5:17.5, 14.25:17.5}); q["T"].update(loop4(6.5)); del q["T"]["tsyn2"], q["T"]["bdrop"]
at(q, fix=(10,11.5,"Last RTL\nfixes"), ffp=(0,1.5,"FP, I/O, CTS\nupdate"), rev=(17.5,18.5,"Phase\nreview"), gds=(12.5,14), cr2=(16.5,17.5), reg=(12.5,15), chk=(11.5,12.5,"RTL fix,\nlint"), drop=(17.5,18.5), sdrop=(17.5,18.5), dchk=(14.5,15.5,"ATPG\ncheck"), ddrop=(17.5,18.5), ctst=(11.5,12.5,"CTS, I/O\ntuning"))
q["T"].update(lopt2=(5,12.5,13.5,"Logic\nopt"), stitch2=(3,13.5,14.5,"Scan\nstitch"), lec2=(2,14.5,15.5,"LEC"), pnr2=(5,14.5,16.5,"P&R of v1.0,\n24 h + checks"), sk2=(6,15.5,16.5,"STA,\nskew"))
q["T"]["bdrop"] = (5,16.5,18.5,"Release\nBE setup")
drop_ = {("tsyn2","sdrop"),("ctst","bdrop"),("dsim","dchk")}
q["links"] = [l for l in q["links"] if l[:2] not in drop_]+[("lec2","sdrop"),("ctst","lopt2"),("pnr2","bdrop"),("stitch2","dchk")]
q["hand"] = [h for h in q["hand"] if h[0] != "tsyn2" and "tsyn2" not in h[1] and h[0] != "bdrop" and not (h[0] == "sta" and "cr2" in h[1])]
i = next(i for i, h in enumerate(q["hand"]) if h[0] == "cr2")
q["hand"][i:i] = [("chk",["lopt2"],4,"v1.0 cand.","RTL v1.0 candidate (regression still running), SDC, DFT IP RTL",{"l":(-.06,-.2),"from":"RTL, FE, DFT"}),("lopt2",["stitch2"],4,"Netlist","Logic-opt netlist of v1.0",{"l":(-.06,.24)}),("stitch2",["pnr2"],4,"Scan","Scan-stitched netlist of v1.0, scan DEF",{"l":(.06,-.2)}),("stitch2",["lec2"],3,"","Scan-stitched netlist of v1.0"),("lec2",["pnr2"],4,"LEC OK","LEC result of v1.0",{"l":(.06,-.2),"into":1,"kind":"gate"}),("pnr2",["sk2"],6,"SPEF","Netlist and SPEF of v1.0",{"v":1,"l":(.07,0),"ready":15.5}),("sk2",["cr2"],9,"Report","Timing, clock + I/O skew of v1.0",{"l":(-.06,.1)})]
q.update(reps=[(2,0,2.5,0,1,0,"top"),(2,2.5,6.5,5,6,0,"left"),(3,6.5,11,5,6,1,"bottom"),(3,7,11,7,7,0,"left"),("1 + new vectors",6.5,12.5,8,8,1,"top"),("1 fits",11.5,15.95,1,3,1,"left"),(5,4.5,11,9,9,1,"left")],
   ms=[(0,"RTL, SDC, DFT IP\nv0.9 in"),(2.5,"Scan netlist"),(6.5,"v0.9 route done"),(16.5,"v1.0 route done"),(18.5,"Stable done")], end=18.5, goal="Nearly clean on RTL v0.9, then RTL v1.0 through scan, P&R and customer review")
# ---- Final
q = G["Final"]; move(q, {11.5:13, 12.5:14, 11:12.5, 13.5:15, 13.86:15.4, 14.33:15.8, 10.5:12, 6.7:6.95, 8.3:9.2, 9.5:10, 5.6:5.55, 4.35:4.15}); q["T"].update(loop4(6)); q["T"]["lfix"] = q["T"]["lfix"][:3]+("IR fix\n(ECO)",)
at(q, sdf=(7.5,12.5), vec2=(13,14), ir2=(14,15), sdf2=(13,15), dsim=(7.5,12), pchk=(13,14), dsim2=(14,15), teco=(6,12.5), sta=(6,12.5), fin=(13,15,"Final STA (+ scan),\nskew, LEC"), pv=(6.5,12.5), gds=(12.5,13), pvs=(13,15), tap=(16,17), cr1=(4,12.5), cr2=(15,16), ffp=(0,1,"Load FP,\nI/O, CTS"), lec=(2,3,"LEC,\nSDC"), eco=(5,5.75,"ECO\nnet"))
q.update(reps=[(2,2,6,5,6,0,"left"),(4,6,12.5,5,6,1,"bottom"),(3,6.5,12.5,7,7,0,"left"),("1 + new vectors",6,12,8,8,1,"top"),("1 ECO fits",3,6,3,3,1,"mid"),(6,4,12.5,9,9,1,"left")], reject=("cr2","teco",15.6,13.4,5.22),
   ms=[(0,"RTL, SDC, DFT\nIP v1.0 in"),(2,"Scan netlist"),(6,"Route done"),(12.5,"ECO cut-off"),(15,"IR, DFT\nsignoff"),(16,"Customer\naccepts"),(17,"Tapeout")], end=17)
PAIRS = {("eco","rst"),("rst","teco"),("lopt","stitch"),("stitch","pnr"),("atpg","fix"),("atpg","feco"),("sk","cr1"),("cr1","sk"),("teco","sta"),("sta","teco"),("lsdf","lsim"),("lsim","lir"),("lsdf2","lvec"),("lvec","lir2"),("chk","tsyn2"),("tsyn2","dchk"),("chk","lopt2"),("lopt2","stitch2"),("stitch2","pnr2"),("gds","sdf2"),("vec2","ir2"),("fin","cr2"),("cr2","tap")}
def crit(n):
    q = G[n]; a = len(q["start"]); b = a+len(q["hand"])
    return {f"H{i}" for i in list(range(1,a+1))+list(range(b+1,b+1+len(q["drops"])))} | {f"H{a+i}" for i, h in enumerate(q["hand"],1) if (h[0],h[1][0]) in PAIRS}
for q in PH: at(q, sk=q["T"]["sk"][1:3]+("STA + skew check (clock, I/O): place,\nCTS (go / stop), route",))
at(G["Initial"], tsyn=(0,1.5,"SDC, I/O skew,\ntrial synth."))
for n in ("Initial","Stable"): at(G[n], lec=G[n]["T"]["lec"][1:3]+("LEC,\nSDC",))
for q in PH:
    q["tags"]["lir2"] = "R12 br"
G["Final"]["tags"]["cr2"] = "R8 bc"
SHORT = {"Opt netlist":"Netlist", "Scan SDC":"SDC", "Reports":"Report", "OK to go on":"OK"}      # narrower days need shorter arrow names
for q in PH:
    for j, h in enumerate(q["hand"]):
        h = list(h); h[3] = SHORT.get(h[3], h[3])
        if q["name"] != "Initial" and h[3] == "New margins": h[3] = "Margins"
        if q["name"] == "Initial" and h[0] == "sta" and h[3] == "Report": h[5] = dict(h[5], l=(.06,1.2))
        if q["name"] == "Initial" and h[:2] == ["tsyn2",["dchk"]]: h += [{}]*(6-len(h)); h[5] = dict(h[5], l=(-.24,0))
        q["hand"][j] = tuple(h)
rows, N = {}, 20
fm = lambda v: f"{int(v*10+.5)/10:.1f}".rstrip("0").rstrip(".")      # rounds half up
for q in PH:
    F.CRIT = crit(q["name"])
    new(q["name"]+" phase", f"{q['name']} Phase: 4 Weeks", f"Internal use   |   Goal: {q['goal']}   |   4 weeks = 20 working days, weekends not counted   |   Durations are estimates")
    tx = frame([(5*i,5*i+5,f"Week {i+1}") for i in range(4)], [(d,d+1,f"Day {d+1}") for d in range(N)], 0, N, q["ms"], range(1,N))
    a, b = tx(q["end"]), tx(N)
    box(a, YTOP-RH*10, b-a, RH*10, fill="#FFF2B8", line="none", name="Reserve"); label(a, YTOP-RH*5-.4, b-a, .8, f"Reserve\n{fm(N-q['end'])} days", 15, bold=True, text_margin=(0,0))
    rows[q["name"]] = chart(q["T"], q["links"], q["hand"], q["reps"], tx, GAP, "Day ", q["start"], q["drops"], q["reject"], q["tags"])
    for dx, t in ((1.35,"R10"),(.89,"R14"),(.43,"R15")): risk(tx(q["T"]["cr1"][2])-dx, YTOP-RH*10, t)
    for k, (r, a1, b1, t) in q["T"].items():
        for k2, (r2, a2, b2, t2) in q["T"].items():
            if k < k2 and r == r2 and a1 < b2 and a2 < b1: print("OVERLAP", q["name"], k, k2)
    legend("R: risks of the 3-week plan (v18). Green: settled on its own by the fourth week. Yellow: still open, or settled only if small. xN fits: rounds there is time for."+(" 3 h: fill, merge, extract." if q["name"] == "Final" else ""))
    rows[q["name"]] = [r if r[8] != "drop" else r[:7]+(20,"") for r in rows[q["name"]]]
# ---- what the fourth week settles. Each risk alone; days late at the end of Final.
RES = N-G["Final"]["end"]                            # 3 days
# id, name, 3-week low/high days late (the 3-week plan's numbers: half a day over is included), extra work low/high in the 4-week plan, why
RISKS = [("R12","New IR vectors (very likely)",1.5,1.5,0,0,"The new SDF and simulation are now in the plan"),
 ("R16","FE and BE wait on each other",1.5,2.5,0,.5,"1.5 days of handoff time are now in the ECO window"),
 ("R4","Extra timing ECO round",1.75,1.75,1.625,1.625,"The spare days cover one extra round"),
 ("R5","Phase inputs arrive a day late",1.5,1.5,1,1,"The spare days cover up to three days"),
 ("R7","Scan rule error after logic opt",2.5,2.5,2,2,"The spare days cover logic opt and stitching again"),
 ("R9","DRC or static EM / IR not clean",1.75,1.75,1.625,1.625,"The spare days cover one more ECO round"),
 ("R6","Wrong macro list (in Initial)",.5,1,0,1,"Initial has 1.5 days of reserve"),
 ("R14","Customer changes timing margins",1.75,5.25,1.625,5.125,"One ECO round fits; signoff again does not"),
 ("R10","Work waits for customer replies",1.5,6.5,1,6,"Up to three blocking replies fit"),
 ("R13","DFT coverage needs an RTL change",2.5,6.5,2,6,"An ECO fits; a rebuild does not"),
 ("R2","P&R misses skew or timing",2.5,7.5,2,8.5,"One more P&R round fits. Stable runs full P&R on v1.0"),
 ("R15","Customer changes skew conditions",2.5,7.5,2,8.5,"One more P&R round fits; a late one does not"),
 ("R3","Full signoff or final sim fails",4.25,4.25,4.125,4.125,"ECO, merge and signoff again take 4.1 days"),
 ("R8","Final timing misses the limit",5.25,5.25,5.125,5.125,"As R3, plus another customer review"),
 ("R11","Dynamic IR needs a second round",4.5,7.5,5.5,5.5,"A second round, with new vectors, takes 6 days"),
 ("R1","RTL bug found late in Final",6.5,14,6,15,"A rebuild takes 6 days or more")]
R4 = [(r,n,a,b,max(0,c-RES) if r != "R6" else 0,max(0,d-RES) if r != "R6" else 0,w) for r,n,a,b,c,d,w in RISKS]
kind = lambda x: 0 if x[5] == 0 else 1 if x[4] == 0 else 2
cnt = [sum(kind(x) == k for x in R4) for k in range(3)]
assert {x[0] for x in R4 if kind(x) == 0} == F.SETTLED
span = lambda a, b: "fits" if b == 0 else (f"+{fm(a)}" if a == b else f"{fm(a) if a else '0'} to {fm(b)}" if not a else f"+{fm(a)} to {fm(b)}")
settled = F.SETTLED.copy(); F.SETTLED.clear()
new("Comparison", f"A Fourth Week Settles {cnt[0]} of 16 Risks, One at a Time; {cnt[2]} Stay Late", "Internal use. Days late at the end of Final if that one risk happens, at 3 and 4 weeks a phase. All are estimates. The 3 spare days cover any one settled risk, not all of them together. Pale bar: up to.")
for i, (big, small) in enumerate(((f"{cnt[0]} settled", f"{cnt[1]} more settled if small,\n{cnt[2]} still late"),("3 spare days","in Final, instead of likely\n1.5 to 2.5 days late"),("12 weeks","to tapeout instead of 9:\nthree weeks later"))):
    x = .35+5.5*i; box(x, 8.95, 5.3, .95, fill=("#DDF1E2","#DDF1E2","#FBE3E0")[i], line="none", name="Key number"); label(x+.1, 8.95, 2.65, .95, big, 25, bold=True, text_color=("#1E6B3A","#1E6B3A",VHOT)[i]); label(x+2.8, 8.95, 2.45, .95, small, 14, text_align=0)
BX, PER = 5.2, .225
for x, t in ((.35,"Risk"),(BX,"Days late:  red = 3 weeks, green = 4 weeks"),(11.0,"What the fourth week does")): label(x, 8.55, 5.5, .3, t, 13, bold=True, text_align=0, text_margin=(0,0))
NAMES = (("Settled","#DDF1E2"),("Settled if small","#FCF3CF"),("Still late","#FBE3E0"))
for i, (r, n, a, b, c, d, w) in enumerate(R4):
    y = 8.3-.425*i-.1*kind(R4[i]); k = kind(R4[i])
    box(.35, y-.2, 16.3, .4, fill="#F6F7F9", line="none", name="Row"); box(15.2, y-.2, 1.45, .4, text=NAMES[k][0], font_pt=12, bold=True, fill=NAMES[k][1], line="none", text_margin=(0,0), name="Result")
    risk(.65, y, r); label(.95, y-.15, 4.2, .3, n, 13, bold=True, text_align=0, text_margin=(0,0))
    for v, lo, col, col2, dy in ((b,a,HOT,"#F4A79E",.02),(d,c,"#2E8B57","#A9D8B8",-.17)):
        if lo: box(BX, y+dy, lo*PER, .15, fill=col, line="none", name="Days late")
        if v > lo: box(BX+lo*PER, y+dy, (v-lo)*PER, .15, fill=col2, line="none", name="Up to")
    label(BX+max(b,d)*PER+.06, y-.15, 2.9, .3, f"{span(a,b)}; {span(c,d)} at 4 weeks", 11, bold=True, text_align=0, text_margin=(0,0)); label(11.0, y-.15, 4.2, .3, w, 11, text_align=0, text_margin=(0,0))
F.TRIM.add("Comparison")
five = sum(d <= 8 for r,n,a,b,c,d,w in RISKS if r != "R6")
new("Options", "Extra Time Settles the Most Risks When It Goes into Final", "Internal use. Same tasks and estimates in every option. Risks are counted one at a time. Green: most settled for its length.")
table([("Option (Initial + Stable + Final)",3.2),("Total",1.3),("Spare days in Final",2.2),("Risks settled",1.8),("What you gain",4.2),("What stays open",3.6)], [(v, f, [INK]*6, False) for v, f in [
 (["3 + 3 + 3 weeks (today)","9 weeks","None: likely 1.5 to 2.5 late","0 of 16","Earliest date","All 16 risks"], ["#FFFFFF"]*6),
 (["3 + 3 + 4 weeks","10 weeks","3","6 of 16","New IR vectors, FE and BE handoff time, one ECO or P&R round in Final","R1, R3, R6, R8, R11; R2, R10, R13, R14, R15 if large"], ["#FFFFFF"]*6),
 (["3 + 4 + 4 weeks","11 weeks","3","6 of 16","As 3 + 3 + 4, and Stable takes RTL v1.0 through scan, P&R and customer review","R1, R3, R6, R8, R11; R2, R10, R13, R14, R15 if large"], ["#FFFFFF"]*6),
 (["3 + 3 + 5 weeks","11 weeks","8",f"{five} of 16","As 3 + 3 + 4, plus a second IR round, failed signoff or a missed timing limit in Final","R6; R1, R2, R15 if large"], ["#DDF1E2"]*6),
 (["4 + 4 + 4 weeks","12 weeks","3","7 of 16","As 3 + 4 + 4, and a third P&R round in Initial","R1, R3, R8, R11; R2, R10, R13, R14, R15 if large"], ["#FFFFFF"]*6)]], .95)
new("Extra week", "How Each Phase Uses the Fourth Week", "Internal use. Days are working days. The 3-week numbers come from 3-week plan v18.")
table([("Phase",1.5),("3 weeks",4.6),("4 weeks",5.4),("Reserve",1.5),("Risks this helps",3.3)], [(v, ["#FFFFFF"]*5, [INK]*5, False) for v in [
 ["Initial","2 P&R rounds, 2 ECO rounds; no time for new IR vectors before the review","3 P&R rounds, 3 ECO rounds; IR loop with new vectors","1.5 days","R2, R6, R12"],
 ["Stable","P&R on RTL v0.9, then only a placement / CTS trial of v1.0 (no logic opt, no scan)","P&R on v0.9, then the v1.0 candidate through logic opt, scan, coverage check, P&R and customer review; its regression ends during P&R","1.5 days","R1, R2, R11, R12, R13"],
 ["Final","15.5 days of work in 15; IR loop with no new vectors; no time for FE and BE handoffs","17 days of work in 20: IR loop with new vectors, plus 1.5 days for handoffs","3 days","All except R6"]]], 1.0)
HP = []
for n in rows:
    F.CRIT = crit(n)
    for k in (0, 1):
        HP.append(f"Handoffs {n}"+(" 2" if k else "")); new(HP[-1], f"Team Handoffs: {n}, 4 Weeks"+(" (continued)" if k else ""), "Internal use. Day 8 = the end of chart column Day 8. Slack = needed minus ready. Orange ID: critical, numbered on the chart. Yellow: no slack. Red: arrives after the receiving task starts.")
        hand_table([r for r in rows[n] if (int(r[0][1:]) > (int(rows[n][-1][0][1:])+1)//2) == bool(k)], "Day ", .38)
write(["Comparison","Options","Extra week","Initial phase","Stable phase","Final phase"]+HP, sys.argv[1], "Four-Week Phase Plan")
