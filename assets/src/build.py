"""Builds the profile artwork. Text is converted to outlines so it looks the same everywhere.

    pip install fonttools brotli
    python assets/src/build.py
"""
import base64
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SRC = Path(__file__).parent
OUT = SRC.parent
FONTS = {w: TTFont(SRC / f"ibm-plex-sans-latin-{w}-normal.woff2") for w in (500, 600)}

# One frame of film: 400 wide, 3:2 picture, eight perforations.
W, H = 400, 366
PX, PY, PW, PH = 14, 54, 372, 248
BASE, EDGE = "#2a2723", "#f0b35a"


def text(s, x, y, size, fill, weight=500, track=0.0, anchor="start"):
    font = FONTS[weight]
    glyphs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    k = size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(hmtx[n][0] * k + track for n in names) - track
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += hmtx[n][0] * k + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def film(number, name, picture, over=""):
    """Film base with real holes, so the page shows through in either theme."""
    d = f"M0 0H{W}V{H}H0Z"
    for y in (24, H - 46):
        for i in range(8):
            x = 25 + i * 50 - 12
            d += (f"M{x+4} {y}h16a4 4 0 0 1 4 4v14a4 4 0 0 1 -4 4h-16"
                  f"a4 4 0 0 1 -4 -4v-14a4 4 0 0 1 4 -4Z")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{name}">'
        f'<path fill="{BASE}" fill-rule="evenodd" d="{d}"/>'
        + text(str(number), PX, 17, 16, EDGE, 600)
        + text(f"{number}A", W / 2 + PX, 17, 16, EDGE, 600)
        + text(name, PX, H - 6, 16, EDGE, 600)
        + f'<clipPath id="p"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="3"/></clipPath>'
        f'<g clip-path="url(#p)"><g transform="translate({PX} {PY})">{picture}</g></g>{over}</svg>'
    )


def silverfix():
    jpg = base64.b64encode((SRC / "silverfix.jpg").read_bytes()).decode()
    picture = f'<image width="{PW}" height="{PH}" href="data:image/jpeg;base64,{jpg}"/>'
    # Grease pencil: the frame picked for printing.
    pencil = (
        "<style>.g{stroke-dasharray:1;animation:d 1.4s .5s ease-in-out both}"
        "@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
        "@media (prefers-reduced-motion:reduce){.g{animation:none}}</style>"
        '<path class="g" pathLength="1" fill="none" stroke="#e8402c" stroke-width="6" '
        'stroke-linecap="round" stroke-linejoin="round" d="M30 66C130 56 270 62 376 58C382 130 372 220 379 305'
        'C270 311 130 303 23 309C16 220 28 130 20 50"/>'
    )
    return film(1, "SilverFix", picture, pencil)


def ship_flow():
    """Cyanotype of the workflow: plan, parallel work, one gate, ship."""
    ink = "#e9f1f5"
    lanes = "".join(
        f'<path d="M104 124C136 124 130 {y} 162 {y}H206C238 {y} 232 124 264 124"/>' for y in (64, 124, 184)
    )
    dots = "".join(f'<circle cx="184" cy="{y}" r="9"/>' for y in (64, 124, 184))
    return film(2, "ship-flow", (
        f'<rect width="{PW}" height="{PH}" fill="#17476f"/>'
        f'<g fill="none" stroke="{ink}" stroke-width="3">{lanes}<path d="M48 124H104M264 124H322"/></g>'
        f'<g fill="#17476f" stroke="{ink}" stroke-width="3"><circle cx="48" cy="124" r="13"/>{dots}</g>'
        f'<path stroke="{ink}" stroke-width="7" d="M268 88V160"/><circle cx="324" cy="124" r="14" fill="{ink}"/>'
        + text("Plan", 48, 168, 19, ink, anchor="middle")
        + text("Build", 184, 224, 19, ink, anchor="middle")
        + text("Verify", 268, 76, 19, ink, anchor="middle")
        + text("Ship", 324, 168, 19, ink, anchor="middle")
    ))


def closer_look():
    """The portfolio's five numbered covers, with one drawn open."""
    cols = [
        (0, 58, "#8d8a85", '<path fill="#5a5854" d="M0 150L30 118L58 142V248H0Z"/>'),
        (58, 140, "#d9d5cd", '<path fill="#a5a19a" d="M0 248V96L70 40V248Z"/><path fill="#3a3835" d="M70 248V40L140 88V248Z"/>'
                             '<path fill="#d9d5cd" d="M92 248V150a13 13 0 0 1 26 0V248Z"/>'),
        (198, 58, "#4a4845", '<circle cx="29" cy="112" r="17" fill="#bdb9b1"/><path fill="#bdb9b1" d="M0 200C0 150 58 150 58 200V248H0Z"/>'),
        (256, 58, "#b4b0a8", '<path fill="#6d6a65" d="M0 200L58 70V130L0 248Z"/>'),
        (314, 58, "#302e2c", '<circle cx="58" cy="140" r="38" fill="#7d7a74"/>'),
    ]
    out = ""
    for i, (x, w, bg, art) in enumerate(cols, 1):
        ink = "#23211f" if i in (2, 4) else "#f4f1ea"
        out += (f'<svg x="{x}" width="{w}" height="{PH}"><rect width="{w}" height="{PH}" fill="{bg}"/>{art}'
                + text(f"{i:02}", 10, 32, 22, ink) + "</svg>")
    return film(3, "Closer Look", out)


def name(fill):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 176" role="img" aria-label="Fabio Liang">'
            + text("Fabio Liang", -10, 136, 176, fill, 600, -6) + "</svg>")


for file, svg in {
    "name-light.svg": name("#1f1d1a"),
    "name-dark.svg": name("#f0ede6"),
    "frame-1-silverfix.svg": silverfix(),
    "frame-2-ship-flow.svg": ship_flow(),
    "frame-3-closer-look.svg": closer_look(),
}.items():
    (OUT / file).write_text(svg)
