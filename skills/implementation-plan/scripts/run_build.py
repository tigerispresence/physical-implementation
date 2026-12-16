"""Runs a chart build script with the portable libraries of these skills (no visio-mcp, no Mac paths needed).
   python3 -B run_build.py <build script> <new file name, no extension> [customer] [--ko] [--collect]
 --ko       Korean copy: titles, subtitles and tables translated with korean-copy/data/ko_terms.json + ko_rules.json
 --collect  with --ko: write nothing, add the untranslated strings to ko_missing.json next to the build script
Output files are written to the current folder. The build script may be one of ../examples or your own copy of one."""
import sys, os, json, runpy
args = [a for a in sys.argv[1:] if not a.startswith("--")]
KO, COLLECT = "--ko" in sys.argv, "--collect" in sys.argv
if len(args) < 2: sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(__file__)); skills = os.path.dirname(os.path.dirname(here))
for d in (here, os.path.join(skills, "pptx-export", "scripts"), os.path.join(skills, "visio-chart", "scripts")): sys.path.insert(0, d)
sys.dont_write_bytecode = True
import flowlib as F
for alias in ("flowlib_v9", "flowlib_v10", "flowlib_v11"): sys.modules[alias] = F
import export_pptx; sys.modules["export_pptx_v6"] = export_pptx
script = os.path.abspath(args[0])
if KO:
    data = os.path.join(skills, "korean-copy", "data")
    F.KO = json.load(open(os.path.join(data, "ko_terms.json"), encoding="utf-8"))
    F.RULES[:] = json.load(open(os.path.join(data, "ko_rules.json"), encoding="utf-8"))
    if COLLECT: F.write = lambda *a, **k: None
sys.path.insert(0, os.path.dirname(script))
sys.argv = [script] + args[1:]
try: runpy.run_path(script, run_name="__main__")
except SystemExit as e:
    if e.code not in (None, 0): raise
if KO:
    if COLLECT:
        mf = os.path.join(os.path.dirname(script), "ko_missing.json")
        old = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else []
        json.dump(old + [m for m in F.MISS if m not in old], open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print("untranslated:", len(F.MISS), "->", mf)
    elif F.MISS:
        print("UNTRANSLATED", len(F.MISS)); [print("  ", repr(m)) for m in F.MISS]
