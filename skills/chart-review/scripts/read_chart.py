"""Read-only dump of one chart (.vsdx + .pptx): page text, task data, Visio vs PowerPoint text, font sizes, off-slide shapes,
and page pictures of both files (needs LibreOffice `soffice` and `pdftoppm`; skipped with a note if missing).
Usage: python3 read_chart.py <file name, no extension>"""
import sys, os, re, zipfile, tempfile, posixpath
sys.dont_write_bytecode = True
from lxml import etree
from collections import Counter
if len(sys.argv) != 2: sys.exit(__doc__)
name = re.sub(r"\.(vsdx|pptx)$", "", sys.argv[1])
V = "{http://schemas.microsoft.com/office/visio/2012/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
norm = lambda t: re.sub(r"\s+", " ", t).strip()
vis, ppt = {}, {}
import shutil, subprocess, glob
def render(path, out, tag):
    """Converts a .vsdx or .pptx to PNG pages with LibreOffice; returns the list of pictures or a note."""
    if not (shutil.which("soffice") and shutil.which("pdftoppm")): return "not rendered: soffice / pdftoppm not installed"
    d = os.path.join(out, tag); os.makedirs(d, exist_ok=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", d, os.path.abspath(path)], capture_output=True, timeout=300)
    pdf = glob.glob(os.path.join(d, "*.pdf"))
    if not pdf: return "not rendered: LibreOffice conversion failed"
    subprocess.run(["pdftoppm", "-r", "110", "-png", pdf[0], os.path.join(d, "page")], capture_output=True, timeout=300)
    return sorted(glob.glob(os.path.join(d, "page*.png")), key=lambda p: int(re.findall(r"(\d+)\.png$", p)[0]))

if os.path.exists(name + ".vsdx"):
    out = tempfile.mkdtemp(prefix="chart_review_")
    pics = render(name + ".vsdx", out, "visio")
    z = zipfile.ZipFile(name + ".vsdx")
    rels = {r.get("Id"): r.get("Target") for r in etree.fromstring(z.read("visio/pages/_rels/pages.xml.rels"))}
    for n, pg in enumerate(etree.fromstring(z.read("visio/pages/pages.xml")).findall(V+"Page"), 1):
        title = pg.get("NameU") or pg.get("Name")
        root = etree.fromstring(z.read(posixpath.join("visio/pages", rels[pg.find(V+"Rel").get(R+"id")])))
        texts, tasks = [], []
        for s in root.iter(V+"Shape"):
            t = s.find(V+"Text"); t = norm("".join(t.itertext())) if t is not None else ""
            if not t: continue
            texts.append(t)
            data = {}
            for row in s.findall(f"{V}Section[@N='Property']/{V}Row"):
                c = {x.get("N"): x.get("V") for x in row.findall(V+"Cell")}
                data[c.get("Label") or row.get("N")] = c.get("Value")
            if data: tasks.append((t, data))
        vis[n] = (title, texts)
        png = pics[n-1] if isinstance(pics, list) and n <= len(pics) else pics
        print(f"\n=== Visio page {n}: {title}\npicture: {png}\ntext: " + " | ".join(texts))
        for t, d in tasks: print("  task:", t, "->", ", ".join(f"{k} {v}" for k, v in d.items()))
else: print(f"MISSING: {name}.vsdx")

if os.path.exists(name + ".pptx"):
    from pptx import Presentation
    p = Presentation(name + ".pptx")
    sp = render(name + ".pptx", out if os.path.exists(name + ".vsdx") else tempfile.mkdtemp(prefix="chart_review_"), "pptx")
    print("\n=== PowerPoint slide pictures:", sp if isinstance(sp, str) else os.path.dirname(sp[0]) if sp else "none")
    print(f"\n=== PowerPoint checks, {len(p.slides)} slides, {p.slide_width/914400:.2f} x {p.slide_height/914400:.2f} in")
    for n, sl in enumerate(p.slides, 1):
        texts, sizes, off = [], Counter(), []
        def take(tf):
            t = norm(tf.text)
            if t: texts.append(t)
            for para in tf.paragraphs:
                for r in para.runs:
                    if r.text.strip() and r.font.size: sizes[r.font.size.pt] += 1
        for s in sl.shapes:
            if s.has_text_frame: take(s.text_frame)
            if getattr(s, "has_table", False) and s.has_table:
                for row in s.table.rows:
                    for c in row.cells: take(c.text_frame)
            if min(s.left, s.top) < -9144 or s.left+s.width > p.slide_width+9144 or s.top+s.height > p.slide_height+9144: off.append(s.name[:40])
        ppt[n] = (sl.shapes.title.text if sl.shapes.title else "", texts)
        print(f"slide {n}: {ppt[n][0]!r}; font sizes {{pt: runs}} {dict(sorted(sizes.items()))}; off the slide: {off or 'none'}")
else: print(f"MISSING: {name}.pptx")

if vis and ppt:
    print("\n=== Visio vs PowerPoint text (by page order)")
    if len(vis) != len(ppt): print(f"page count differs: Visio {len(vis)}, PowerPoint {len(ppt)}")
    for n in sorted(set(vis) & set(ppt)):
        a, b = Counter(vis[n][1]), Counter(ppt[n][1])
        print(f"page {n}: only in Visio {dict(a-b) or 'nothing'}; only in PowerPoint {dict(b-a) or 'nothing'}")
