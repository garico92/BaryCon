"""Generate the BaryCon logo (light/dark wordmark + standalone icon) as path-only SVGs.

Concept: a galaxy-group/cluster halo (disk) with an exploded pie wedge whose opening
angle is the cosmic baryon fraction, f_b = Omega_b/Omega_m = 0.157 -> 56.5 deg.

Usage (from anywhere; files are written to docs/logo/):

    BARYCON_LOGO_FONT=/path/to/InterDisplay-Bold.otf python tools/make_logo.py

Needs fontTools and the Inter Display Bold font (https://rsms.me/inter/). The PNG
versions are written too if cairosvg is installed (pip install cairosvg).
"""
import math
import os
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT = os.environ.get("BARYCON_LOGO_FONT", "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
OUT = Path(__file__).resolve().parents[1] / "docs" / "logo"
if not Path(FONT).is_file():
    sys.exit(f"Font not found: {FONT}\nSet BARYCON_LOGO_FONT to the path of InterDisplay-Bold.otf")
FB = 0.157                       # cosmic baryon fraction
NAVY, NAVY_LIGHT = "#1b2550", "#e8ebf7"
AMBER = "#f28c28"

# ----------------------------------------------------------------- icon geometry
CX, CY, R = 60.0, 60.0, 46.0
ANG = 360 * FB                   # wedge opening angle
BIS = 40.0                       # bisector direction (deg, counter-clockwise from +x)
POP = 8.0                        # how far the wedge is pulled out


def pt(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy - r * math.sin(a)   # SVG y points down


def wedge(cx, cy, r, a0, a1):
    """Closed pie slice from angle a0 to a1 (counter-clockwise, degrees)."""
    x0, y0 = pt(cx, cy, r, a0)
    x1, y1 = pt(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return (f"M{cx:.2f},{cy:.2f} L{x0:.2f},{y0:.2f} "
            f"A{r},{r} 0 {large} 0 {x1:.2f},{y1:.2f} Z")


a0, a1 = BIS - ANG / 2, BIS + ANG / 2
halo = wedge(CX, CY, R, a1, a0 + 360)                 # the 84.3% "dark matter" part
dx, dy = POP * math.cos(math.radians(BIS)), -POP * math.sin(math.radians(BIS))
bary = wedge(CX + dx, CY + dy, R, a0, a1)             # the exploded baryon wedge

# a few member galaxies inside the halo (position as fraction of R, angle, size, opacity)
members = [(0.0, 0, 3.4, 1.0), (0.42, 160, 1.9, .85), (0.55, 235, 1.6, .7),
           (0.33, 290, 1.4, .6), (0.70, 195, 1.2, .5), (0.62, 120, 1.3, .55),
           (0.78, 260, 1.0, .45)]
dots = "".join(
    f'<circle cx="{pt(CX, CY, f*R, a)[0]:.2f}" cy="{pt(CX, CY, f*R, a)[1]:.2f}" '
    f'r="{s}" fill="#ffffff" fill-opacity="{o}"/>' for f, a, s, o in members)


def icon_group(prefix):
    return f'''<defs>
    <radialGradient id="{prefix}halo" cx="{CX}" cy="{CY}" r="{R}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#7c8cf0"/>
      <stop offset="0.45" stop-color="#3d4bb0"/>
      <stop offset="1" stop-color="{NAVY}"/>
    </radialGradient>
    <linearGradient id="{prefix}bary" x1="{CX}" y1="{CY+dy}" x2="{CX+R}" y2="{CY-R}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffc24a"/>
      <stop offset="1" stop-color="#f0641e"/>
    </linearGradient>
  </defs>
  <path d="{halo}" fill="url(#{prefix}halo)"/>
  <path d="{bary}" fill="url(#{prefix}bary)"/>
  {dots}'''


# ----------------------------------------------------------------- text to paths
font = TTFont(FONT)
gs, cmap = font.getGlyphSet(), font.getBestCmap()
upm = font["head"].unitsPerEm
hmtx = font["hmtx"]
kern = {}
if "GPOS" not in font and "kern" in font:      # Inter kerns via GPOS; spacing is fine without
    pass


def text_path(text, x, baseline, size, tracking=-0.01):
    s = size / upm
    out, cur = [], x
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cur, baseline)))
        out.append(pen.getCommands())
        cur += hmtx[g][0] * s + tracking * size
    return " ".join(out), cur


SIZE, BASE, X0 = 62, 82, 128
p_bary, xe = text_path("Bary", X0, BASE, SIZE)
p_con, xe2 = text_path("Con", xe + 1, BASE, SIZE)
W = math.ceil(xe2 + 10)


def wordmark(bary_color, prefix):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 120" width="{W*2}" height="240" role="img" aria-label="BaryCon">
  <title>BaryCon</title>
  {icon_group(prefix)}
  <path d="{p_bary}" fill="{bary_color}"/>
  <path d="{p_con}" fill="{AMBER}"/>
</svg>
'''


OUT.mkdir(parents=True, exist_ok=True)
(OUT / "barycon_logo.svg").write_text(wordmark(NAVY, "l"))
(OUT / "barycon_logo_dark.svg").write_text(wordmark(NAVY_LIGHT, "d"))
(OUT / "barycon_icon.svg").write_text(
    f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="240" height="240" role="img" aria-label="BaryCon icon">
  <title>BaryCon</title>
  {icon_group("i")}
</svg>
''')
try:
    import cairosvg
    cairosvg.svg2png(url=str(OUT / "barycon_logo.svg"), write_to=str(OUT / "barycon_logo.png"))
    cairosvg.svg2png(url=str(OUT / "barycon_icon.svg"), write_to=str(OUT / "barycon_icon.png"))
except ImportError:
    print("cairosvg not installed: PNG versions not updated")
print("written to", OUT, "| width", W, "| wedge angle", round(ANG, 1))
