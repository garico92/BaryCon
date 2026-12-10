"""Generate the BaryCon logo: light/dark wordmark and standalone icon, as path-only SVGs.

Concept: a galaxy-group/cluster halo (disk) with an exploded pie wedge whose opening angle
is the cosmic baryon fraction, f_b = Omega_b/Omega_m = 0.157 -> 56.5 deg. The wedge and
"Bary" share the baryon colour (amber); the halo and "Con" share the blues. Both words fade
from light (top) to deep (bottom).

Usage (from anywhere):  python tools/make_logo.py
Font: Inter Display Bold (OFL). Set BARYCON_LOGO_FONT to its path if it is not found.
Output: docs/logo/*.svg, plus *.png if cairosvg (or rsvg-convert) is available.
"""
import math
import os
import shutil
import subprocess
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parents[1] / "docs" / "logo"

FONT_CANDIDATES = [
    os.environ.get("BARYCON_LOGO_FONT", ""),
    "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
    "~/Library/Fonts/InterDisplay-Bold.otf",
    "/Library/Fonts/InterDisplay-Bold.otf",
    "~/.local/share/fonts/InterDisplay-Bold.otf",
]

FB = 0.157                                   # cosmic baryon fraction
NAVY = "#1b2550"                             # halo edge
AMBER = ("#fbab2b", "#e8590c")               # baryon wedge and "Bary" (gradient, top -> bottom)
CON_LIGHT = ("#5b6be0", "#2e3a96")           # "Con" on light backgrounds (halo blues, contrast >= 4.5)
CON_DARK = ("#c9d0fb", "#8f9cf2")            # "Con" on dark backgrounds (contrast >= 7.4)
HALO = ("#7c8cf0", "#3d4bb0", NAVY)          # halo radial gradient

# ----------------------------------------------------------------- icon geometry
CX, CY, R = 60.0, 60.0, 46.0
BIS = 140.0                  # wedge direction (deg, counter-clockwise from +x): up-left
POP = 8.0                    # how far the wedge is pulled out
A0, A1 = BIS - 180 * FB, BIS + 180 * FB


def pt(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy - r * math.sin(a)   # SVG y points down


def wedge(cx, cy, r, a0, a1):
    """Closed pie slice from angle a0 to a1 (counter-clockwise, degrees)."""
    x0, y0 = pt(cx, cy, r, a0)
    x1, y1 = pt(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{cx:.2f},{cy:.2f} L{x0:.2f},{y0:.2f} A{r},{r} 0 {large} 0 {x1:.2f},{y1:.2f} Z"


DX, DY = POP * math.cos(math.radians(BIS)), -POP * math.sin(math.radians(BIS))
HALO_PATH = wedge(CX, CY, R, A1, A0 + 360)            # the 84.3% "dark matter" part
WEDGE_PATH = wedge(CX + DX, CY + DY, R, A0, A1)       # the exploded baryon wedge
WX, WY = pt(CX + DX, CY + DY, R, BIS)                 # wedge gradient end point

# member galaxies: (radius as fraction of R, angle, size, opacity); kept out of the wedge
MEMBERS = [(0.0, 0, 3.4, 1.0), (0.42, 160, 1.9, .85), (0.55, 235, 1.6, .7),
           (0.33, 290, 1.4, .6), (0.70, 195, 1.2, .5), (0.62, 120, 1.3, .55),
           (0.78, 260, 1.0, .45)]


def dots():
    out = []
    for f, a, s, o in MEMBERS:
        if f > 0 and A0 - 8 <= a % 360 <= A1 + 8:
            a = (a + 180) % 360
        x, y = pt(CX, CY, f * R, a)
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{s}" fill="#ffffff" fill-opacity="{o}"/>')
    return "".join(out)


def defs(p, con=CON_LIGHT):
    return f'''<defs>
    <radialGradient id="{p}halo" cx="{CX}" cy="{CY}" r="{R}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{HALO[0]}"/><stop offset="0.45" stop-color="{HALO[1]}"/><stop offset="1" stop-color="{HALO[2]}"/>
    </radialGradient>
    <linearGradient id="{p}wedge" x1="{CX + DX:.2f}" y1="{CY + DY:.2f}" x2="{WX:.2f}" y2="{WY:.2f}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{AMBER[0]}"/><stop offset="1" stop-color="{AMBER[1]}"/>
    </linearGradient>
    <linearGradient id="{p}text" x1="0" y1="30" x2="0" y2="96" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{AMBER[0]}"/><stop offset="1" stop-color="{AMBER[1]}"/>
    </linearGradient>
    <linearGradient id="{p}con" x1="0" y1="30" x2="0" y2="96" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{con[0]}"/><stop offset="1" stop-color="{con[1]}"/>
    </linearGradient>
  </defs>'''


def icon(p):
    return f'''<path d="{HALO_PATH}" fill="url(#{p}halo)"/>
  <path d="{WEDGE_PATH}" fill="url(#{p}wedge)"/>
  {dots()}'''


# ----------------------------------------------------------------- text to paths
def find_font():
    for c in FONT_CANDIDATES:
        if c and Path(c).expanduser().is_file():
            return Path(c).expanduser()
    raise SystemExit("Inter Display Bold not found: set BARYCON_LOGO_FONT=/path/to/InterDisplay-Bold.otf "
                     "(free from https://github.com/rsms/inter/releases)")


def text_path(font, text, x, baseline, size, tracking=-0.01):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    s, out, cur = size / font["head"].unitsPerEm, [], x
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cur, baseline)))
        out.append(pen.getCommands())
        cur += font["hmtx"][g][0] * s + tracking * size
    return " ".join(out), cur


def write_png(svg_path, height=240):
    png = svg_path.with_suffix(".png")
    try:
        import cairosvg
        cairosvg.svg2png(url=str(svg_path), write_to=str(png), output_height=height)
    except ImportError:
        if not shutil.which("rsvg-convert"):
            print(f"  (no cairosvg / rsvg-convert: skipped {png.name})")
            return
        subprocess.run(["rsvg-convert", "-h", str(height), str(svg_path), "-o", str(png)], check=True)
    print("  wrote", png.relative_to(OUT.parents[1]))


def main():
    font = TTFont(find_font())
    SIZE, BASE, X0 = 62, 82, 128
    p_bary, xe = text_path(font, "Bary", X0, BASE, SIZE)
    p_con, xe2 = text_path(font, "Con", xe + 1, BASE, SIZE)
    W = math.ceil(xe2 + 10)

    def wordmark(con, p):
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 120" width="{W * 2}" height="240" role="img" aria-label="BaryCon">
  <title>BaryCon</title>
  {defs(p, con)}
  {icon(p)}
  <path d="{p_bary}" fill="url(#{p}text)"/>
  <path d="{p_con}" fill="url(#{p}con)"/>
</svg>
'''

    files = {
        "barycon_logo.svg": wordmark(CON_LIGHT, "l"),
        "barycon_logo_dark.svg": wordmark(CON_DARK, "d"),
        "barycon_icon.svg": f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="240" height="240" role="img" aria-label="BaryCon icon">
  <title>BaryCon</title>
  {defs("i")}
  {icon("i")}
</svg>
''',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    for name, svg in files.items():
        (OUT / name).write_text(svg)
        print("  wrote", (OUT / name).relative_to(OUT.parents[1]))
    for name in ("barycon_logo.svg", "barycon_icon.svg"):
        write_png(OUT / name)
    print(f"wedge: {360 * FB:.1f} deg at {BIS:.0f} deg")


if __name__ == "__main__":
    main()
