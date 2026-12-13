"""Korean copy of a chart: titles, subtitles and table pages in Korean, timelines unchanged, technical terms in English.
   /Users/youngkyulee/Downloads/_parser/visio-mcp/.venv/bin/python -B build_ko.py <build script> <new file name, no extension> [customer] [--collect]
Translations: ko_terms.json (exact strings) and ko_rules.json (patterns with numbers)."""
import sys, os, json, runpy
args = [a for a in sys.argv[1:] if a != "--collect"]; collect = "--collect" in sys.argv
if len(args) < 2: sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import flowlib_v11 as F
sys.modules["flowlib_v9"] = sys.modules["flowlib_v10"] = F
F.KO = json.load(open(os.path.join(here, "ko_terms.json"), encoding="utf-8")) if os.path.exists(os.path.join(here, "ko_terms.json")) else {}
F.RULES[:] = json.load(open(os.path.join(here, "ko_rules.json"), encoding="utf-8")) if os.path.exists(os.path.join(here, "ko_rules.json")) else []
if collect:
    F.write = lambda *a, **k: None
sys.argv = [args[0]] + args[1:]
try: runpy.run_path(os.path.join(here, args[0]), run_name="__main__")
except SystemExit as e:
    if e.code not in (None, 0): raise
if collect:
    mf = os.path.join(here, "ko_missing.json"); old = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else []
    json.dump(old+[m for m in F.MISS if m not in old], open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
elif F.MISS: print("UNTRANSLATED", len(F.MISS)); [print("  ", repr(m)) for m in F.MISS]
