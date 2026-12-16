"""Finds Arial (or a metric-compatible substitute) on macOS, Windows or Linux, for text-width measurement."""
import os
from PIL import ImageFont
_C = {False: ["/System/Library/Fonts/Supplemental/Arial.ttf", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf"],
      True: ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf",
             "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf"]}
def arial(bold, size):
    for p in _C[bool(bold)]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    raise SystemExit("No Arial or Liberation Sans font found; install one (Liberation Sans has the same widths as Arial).")
