"""Measures every page for text that overlaps, spills or is covered. Called by flowlib's write(). Arial metrics, which are wider than Visio's usual default."""
from PIL import ImageFont
D = "/System/Library/Fonts/Supplemental/Arial"
FN = {True: ImageFont.truetype(D+" Bold.ttf", 200), False: ImageFont.truetype(D+".ttf", 200)}
K = 7.5/(10.88-1.42)
import functools
_w = functools.lru_cache(None)(lambda t, b: FN[b].getlength(t)/200/72)
wid = lambda t, pt, b: _w(t, bool(b))*pt
def wrap(t, pt, b, w):
    out = []
    for para in t.split("\n"):
        cur = ""
        for word in para.split(" "):
            n = (cur+" "+word) if cur else word
            if cur and wid(n, pt, b) > w: out.append(cur); cur = word
            else: cur = n
        out.append(cur)
    return out
def ppt(pt): return max(9 if pt >= 11 else 8, round(pt*K*2)/2)/K
hit = lambda a, b, m=.015: min(a[2],b[2])-max(a[0],b[0]) > m and min(a[3],b[3])-max(a[1],b[1]) > m
def seg(c): return list(zip(c.route, c.route[1:]))
def check(pages, TABLES):
    n = 0
    for pg in pages:
        seen = set()
        for mode in ("Visio", "PPTX"):
            def say(*a):
                nonlocal n
                if a not in seen: seen.add(a); n += 1; print("CHECK", pg.name, "|", mode, "|", *a)
            tab = TABLES.get(pg.name)
            if tab:
                top = tab["top"]
                W = tab["widths"]
                if mode == "PPTX":
                    W = [max(w, .7 if w < .62 else 1.0 if w < 1.0 else 1.3 if w == 1.0 else w) for w in W]; W[W.index(max(W))] -= sum(W)-sum(tab["widths"]); W = [w*.97 for w in W]
                for (vals, _, _, bold), hh in zip(tab["rows"], tab["heights"]):
                    for j, (v, w) in enumerate(zip(vals, W)):
                        size = 11 if mode == "Visio" else (9 if len(tab["rows"]) > 10 else 10)/K
                        b = bold or (mode == "PPTX" and j == 0)
                        L = wrap(v, size, b, w-.14)
                        if len(L)*size*1.2/72 > hh or max(wid(l,size,b) for l in L) > w-.1: say("TABLE CELL", v[:50], len(L), "lines")
            txt = []
            for i, s in enumerate(pg.shapes):
                if not s.text: continue
                if tab and s.line == "#C8CDD2": continue
                pt = s.font_pt or 9
                if mode == "PPTX" and i: pt = int(pt*K*2)/2/K if (s.name or "").startswith(("Task","Handoff H","Risk R","Rounds","Lane")) else ppt(pt)
                if i == 0 and mode == "PPTX": pt = 22/K
                w, h = s.w, s.h; l, r = s.text_margin or (.06, .06)
                solo = len(s.text) <= 3
                free = s.fill == "none" and s.line == "none"
                avail = 1e9 if solo and mode == "PPTX" else w-l-r
                L = wrap(s.text, pt, s.bold, avail) if i else [s.text]
                if len(L) > len(s.text.split("\n")): say("WRAPS", repr(s.text[:60]), f"{max(wid(t,pt,s.bold) for t in s.text.split(chr(10))):.2f} in {w-l-r:.2f}")
                tw, th = max(wid(t, pt, s.bold) for t in L), len(L)*pt*1.17/72
                if s.angle:
                    if tw > w or th > h: say("SPILLS", repr(s.text))
                    tw, th = th, tw; bx = (s.x-h/2, s.y-w/2, s.x+h/2, s.y+w/2)
                else: bx = (s.x-w/2, s.y-h/2, s.x+w/2, s.y+h/2)
                if not free and not s.angle and (tw > w+.005 or th > h+.02): say("SPILLS", repr(s.text), f"text {tw:.2f}x{th:.2f} box {w:.2f}x{h:.2f}")
                x0 = bx[0]+l if s.text_align == 0 else s.x-tw/2
                y1 = bx[3] if s.valign == 0 else s.y+th/2
                # ink only: trim the leading
                tr = pt*.2/72
                ink = []
                for q, t in enumerate(L):
                    lw = wid(t, pt, s.bold) if not s.angle else tw; xx = x0 if s.text_align == 0 else s.x-lw/2
                    if s.angle: ink = [(s.x-tw/2, s.y-th/2, s.x+tw/2, s.y+th/2)]; break
                    yb = y1-(q+1)*pt*1.17/72; ink.append((xx, yb+tr, xx+lw, yb+pt*1.17/72-tr*.6))
                txt.append((s, ink))
                for k in ink:
                    if k[0] < .1 or k[2] > 16.95: say("OFF PAGE", repr(s.text[:50]))
            allb = [(s, (s.x-s.w/2, s.y-s.h/2, s.x+s.w/2, s.y+s.h/2)) for s in pg.shapes if not s.angle]
            tag = lambda s: s.name and s.name.startswith(("Handoff H", "Risk R", "Rounds"))
            for a in range(len(txt)):
                s, ia = txt[a]
                for t, ib in txt[a+1:]:
                    if any(hit(x, y) for x in ia for y in ib): say("TEXT/TEXT", repr(s.text[:30]), repr(t.text[:30]))
                for t, b in allb:                # solid shapes: badges over text, task boxes over labels
                    if t is s or t.fill == "none": continue
                    z = pg.shapes.index(t) > pg.shapes.index(s)
                    nm = t.name or ""
                    if tag(t) or (nm.startswith("Task") or nm == "Milestone"):
                        if not tag(s) or tag(t):
                            if any(hit(x, b, .012) for x in ia): say("SHAPE/TEXT", nm, "over", repr(s.text[:30]))
                        elif tag(s): pass
                    elif (nm == "Reserve" and t.text is None or nm == "Repeats"):
                        for x in ia:                # edge of a loop frame through text
                            if s.fill == "none" and hit(x, b, 0) and not (b[0] <= x[0] and b[2] >= x[2] and b[1] <= x[1] and b[3] >= x[3]): say("EDGE/TEXT", nm, repr(s.text[:30]))
                for c in pg.conns:
                    for (xa,ya),(xb,yb) in seg(c):
                        g = (min(xa,xb)-.012, min(ya,yb)-.012, max(xa,xb)+.012, max(ya,yb)+.012)
                        if tag(s): continue
                        if s.name and s.name.startswith("Task"): continue
                        if any(hit(g, x, .004) for x in ia): say("LINE/TEXT", repr(s.text[:30]), f"line at {xa:.2f},{ya:.2f}-{xb:.2f},{yb:.2f}")
            if mode == "Visio":
                B = [(s, b) for s, b in allb if tag(s)]
                for i, (s, b) in enumerate(B):
                    for t, c in B[i+1:]:
                        if hit(b, c, .02): say("BADGE/BADGE", s.name, s.text, t.name, t.text)
                    for c in pg.conns:
                        x, y = c.route[-1]; px, py = c.route[-2]
                        dx, dy = (x > px)-(x < px), (y > py)-(y < py)
                        hx, hy = x-dx*.06, y-dy*.06
                        if b[0] < hx < b[2] and b[1] < hy < b[3]: say("BADGE/ARROWHEAD", s.name, s.text, f"at {x:.2f},{y:.2f}")
                    for t, c in allb:
                        if (t.name or "").startswith("Task") and hit(b, c, .004): say("BADGE/TASK", s.name, t.text)
                    for c in pg.conns:
                        for (xa,ya),(xb,yb) in seg(c):
                            g = (min(xa,xb)-.005, min(ya,yb)-.005, max(xa,xb)+.005, max(ya,yb)+.005)
                            if hit(g, b, .004) and abs(xa-xb) < .01 and abs(xa-s.x) > .03: say("LINE/BADGE", s.name, s.text, f"x {xa:.2f} vs {s.x:.2f}")
                            if hit(g, b, .004) and abs(ya-yb) < .01 and abs(xa-xb) > .01: say("LINE/BADGE", s.name, s.text, f"y {ya:.2f}")
                T = [(s, b) for s, b in allb if (s.name or "").startswith("Task")]
                for i, (s, b) in enumerate(T):
                    for t, c in T[i+1:]:
                        if hit(b, c, .005): say("TASK/TASK", s.text, t.text)
    print("CHECK total", n)
