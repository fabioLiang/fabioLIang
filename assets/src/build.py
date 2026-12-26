"""Builds the profile artwork. Text is converted to outlines so it looks the same everywhere.

    pip install fonttools brotli
    python assets/src/build.py
"""
import base64
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SRC = Path(__file__).parent
OUT = SRC.parent
FONTS = {w: TTFont(SRC / f"ibm-plex-sans-latin-{w}-normal.woff2") for w in (500, 600)}
# Only holds the characters in TAGLINE; swap in the full Noto Sans SC to change it.
FONTS["sc"] = TTFont(SRC / "noto-sans-sc-subset.woff2")
TAGLINE = "拍照，也写软件。"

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


def loop(name, count, seconds):
    """CSS that shows `count` stacked layers one at a time."""
    share = 100 / count
    return (f".{name}{{opacity:0;animation:{name} {seconds}s linear infinite}}.{name}0{{opacity:1}}"
            f"@keyframes {name}{{0%,{share-4:.1f}%{{opacity:1}}{share:.1f}%,96%{{opacity:0}}100%{{opacity:1}}}}"
            + "".join(f".{name}{i}{{animation-delay:{(i - count) * seconds / count if i else 0}s}}" for i in range(count)))


STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def silverfix():
    """Three real SilverFix exports, with the frame picked in grease pencil."""
    layers = ""
    for i, file in enumerate(("silverfix.jpg", "silverfix-film-35mm.jpg", "silverfix-palette-bar.jpg")):
        jpg = base64.b64encode((SRC / file).read_bytes()).decode()
        layers += (f'<g class="f f{i}"><rect width="{PW}" height="{PH}" fill="#171513"/>'
                   f'<image width="{PW}" height="{PH}" href="data:image/jpeg;base64,{jpg}"/></g>')
    pencil = (
        "<style>.g{stroke-dasharray:1;animation:d 1.4s 2.6s ease-in-out both}"
        "@keyframes d{from{stroke-dashoffset:1;opacity:0}1%{opacity:1}to{stroke-dashoffset:0}}"
        + loop("f", 3, 12) + STILL + "</style>"
        '<path class="g" pathLength="1" fill="none" stroke="#e8402c" stroke-width="6" '
        'stroke-linecap="round" stroke-linejoin="round" d="M30 66C130 56 270 62 376 58C382 130 372 220 379 305'
        'C270 311 130 303 23 309C16 220 28 130 20 50"/>'
    )
    return film(1, "SilverFix", layers, pencil)


def ship_flow():
    """Cyanotype of the workflow: plan, parallel work, one gate, ship."""
    ink, hot = "#e9f1f5", "#ffc46b"
    paths = [f"M48 124H104C136 124 130 {y} 162 {y}H206C238 {y} 232 124 264 124" for y in (64, 124, 184)]
    lanes = "".join(f'<path d="{d}"/>' for d in paths)
    pulses = "".join(f'<path class="r" pathLength="100" style="animation-delay:{i * .18}s" d="{d}"/>' for i, d in enumerate(paths))
    dots = "".join(f'<circle cx="184" cy="{y}" r="9"/>' for y in (64, 124, 184))
    css = ("<style>.r,.s{stroke-dasharray:12 200;stroke-dashoffset:14;animation:r 4s cubic-bezier(.5,0,.4,1) infinite}"
           "@keyframes r{0%{stroke-dashoffset:14}50%,100%{stroke-dashoffset:-102}}"
           ".s{animation-name:s}@keyframes s{0%,60%{stroke-dashoffset:14}76%,100%{stroke-dashoffset:-102}}"
           ".v{animation:v 4s infinite}@keyframes v{0%,50%{stroke:#e9f1f5}58%,84%{stroke:#ffc46b}100%{stroke:#e9f1f5}}"
           ".e{animation:e 4s infinite}@keyframes e{0%,68%{fill:#e9f1f5}76%,88%{fill:#ffc46b}100%{fill:#e9f1f5}}"
           + STILL + "</style>")
    return film(2, "ship-flow", (
        f'{css}<rect width="{PW}" height="{PH}" fill="#17476f"/>'
        f'<g fill="none" stroke="{ink}" stroke-width="3">{lanes}<path d="M264 124H322"/></g>'
        f'<g fill="none" stroke="{hot}" stroke-width="6" stroke-linecap="round">{pulses}'
        f'<path class="s" pathLength="100" d="M264 124H322"/></g>'
        f'<g fill="#17476f" stroke="{ink}" stroke-width="3"><circle cx="48" cy="124" r="13"/>{dots}</g>'
        f'<path class="v" stroke="{ink}" stroke-width="7" d="M268 88V160"/>'
        f'<circle class="e" cx="324" cy="124" r="14" fill="{ink}"/>'
        + text("Plan", 48, 168, 19, ink, anchor="middle")
        + text("Build", 184, 224, 19, ink, anchor="middle")
        + text("Verify", 268, 76, 19, ink, anchor="middle")
        + text("Ship", 324, 168, 19, ink, anchor="middle")
    ))


def closer_look():
    """The portfolio's five numbered covers, opening one after another."""
    covers = [
        ("#8d8a85", "#f4f1ea", '<circle cx="104" cy="82" r="15" fill="#d9d5cd"/><path fill="#5a5854" d="M0 150L36 112L70 146L104 104L140 140V248H0Z"/>'
                               '<path fill="#3a3835" d="M0 206L60 176L140 212V248H0Z"/>'),
        ("#d9d5cd", "#23211f", '<path fill="#a5a19a" d="M0 248V96L70 40V248Z"/><path fill="#3a3835" d="M70 248V40L140 88V248Z"/>'
                               '<path fill="#d9d5cd" d="M92 248V150a13 13 0 0 1 26 0V248Z"/>'),
        ("#4a4845", "#f4f1ea", '<circle cx="70" cy="112" r="27" fill="#bdb9b1"/><path fill="#bdb9b1" d="M14 248C14 130 126 130 126 248Z"/>'),
        ("#b4b0a8", "#23211f", '<path fill="#6d6a65" d="M0 200L140 60V120L0 248Z"/><path fill="#3a3835" d="M60 248L140 168V248Z"/>'),
        ("#302e2c", "#f4f1ea", '<circle cx="84" cy="140" r="46" fill="#7d7a74"/><circle cx="102" cy="126" r="46" fill="#302e2c"/>'),
    ]
    css, out = "", ""
    for i, (bg, ink, art) in enumerate(covers):
        shut, open_ = 58 * i + 82, 58 * i  # a cover sits 82 further right while an earlier one is open
        if i:
            css += (f".c{i}{{transform:translateX({open_ if i < 2 else shut}px);animation:c{i} 15s cubic-bezier(.7,0,.2,1) infinite}}"
                    f"@keyframes c{i}{{0%,{20*i-6}%{{transform:translateX({shut}px)}}{20*i}%,94%{{transform:translateX({open_}px)}}"
                    f"100%{{transform:translateX({shut}px)}}}}")
        out += (f'<g class="c{i}"><rect width="142" height="{PH}" fill="{bg}"/>{art}' + text(f"{i + 1:02}", 10, 32, 22, ink) + "</g>")
    return film(3, "Closer Look", f"<style>{css}{STILL}</style>{out}")


# Hero: an iris opens on a lake at dusk (dark theme) or morning (light theme).
HW, HH, SHORE = 1280, 560, 424


def ridge(seed, base, height, rough=0.52):
    """Jagged skyline from midpoint displacement."""
    rng = random.Random(seed)
    ys = [rng.uniform(-.5, .5) for _ in range(5)]
    step = .5
    while len(ys) < 257:
        ys = [v for a, b in zip(ys, ys[1:]) for v in (a, (a + b) / 2 + rng.uniform(-step, step))] + [ys[-1]]
        step *= rough
    lo, hi = min(ys), max(ys)
    return [(i * HW / 256, base - height * (y - lo) / (hi - lo)) for i, y in enumerate(ys)]


def area(points):
    return "M" + "L".join(f"{x:.0f} {y:.1f}" for x, y in points) + f"V{SHORE}H0Z"


def pines(seed, spans):
    rng, d = random.Random(seed), ""
    for lo, hi, tall in spans:
        x = lo
        while x < hi:
            edge = abs((x - lo) / (hi - lo) - (0 if lo <= 0 else 1))
            h = tall * (1 - .75 * edge) * rng.uniform(.65, 1.1)
            y = SHORE + 4
            for k in range(4):  # stacked boughs
                w, top = h * (.2 - .035 * k), y - h * (.22 + .26 * k) - h * .2
                d += f"M{x - w:.0f} {y - h * (.05 + .22 * k):.0f}L{x:.0f} {top:.0f}L{x + w:.0f} {y - h * (.05 + .22 * k):.0f}Z"
            x += rng.uniform(10, 24)
    return f"{d}M0 {SHORE - 3}H{HW}V{SHORE + 3}H0Z"


def hero(t):
    grad = lambda i, stops: (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(
        f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>")
    rng = random.Random(4)
    stars = "".join(f'<circle class="t" style="animation-delay:{rng.uniform(-6, 0):.1f}s" cx="{rng.uniform(0, HW):.0f}" '
                    f'cy="{rng.uniform(0, 190):.0f}" r="{rng.uniform(.7, 1.9):.1f}"/>' for _ in range(90 if t["stars"] else 0))
    land = (f'<path fill="url(#m1)" d="{area(ridge(11, 400, 190))}"/>',
            f'<path fill="url(#m2)" d="{area(ridge(23, 412, 128))}"/>'
            f'<path fill="url(#m3)" d="{area(ridge(37, 424, 66))}"/>'
            f'<path fill="{t["pine"]}" d="{pines(8, [(-10, 330, 150), (990, 1290, 118)])}"/>')
    title = text("Fabio Liang", HW / 2 - 4, 300, 236, t["name"], 600, -8, "middle")
    sun = f'<circle class="u" cx="860" cy="330" r="300" fill="url(#glow)"/><circle cx="860" cy="330" r="46" fill="{t["sun"]}"/>'
    ripples = ""
    for i in range(26):
        y = SHORE + 8 + i * 5
        if 466 < y < 528:  # keep the water calm behind the tagline
            continue
        w = rng.uniform(30, 130) * (1 + i / 20)
        x = 860 + rng.gauss(0, 60 + i * 9) - w / 2
        ripples += f'<rect class="w" style="animation-delay:{rng.uniform(-7, 0):.1f}s" x="{x:.0f}" y="{y}" width="{w:.0f}" height="2" rx="1"/>'
    # Each blade is the 45-degree wedge between two neighbouring sides of the opening.
    a, far = math.radians(112.5), 2600
    wedge = f"M0 0L{far * math.cos(a):.0f} {-far * math.sin(a):.0f}H{-far * math.cos(a):.0f}Z"
    blades = "".join(f'<g transform="rotate({45 * i})"><path class="b" fill="{"#1b1a1c" if i % 2 else "#232225"}" d="{wedge}"/></g>' for i in range(8))
    css = (".b{transform:translateX(960px);stroke:#47454a;stroke-width:1.5;animation:b 2.3s .5s cubic-bezier(.75,0,.2,1) both}"
           "@keyframes b{from{transform:translateX(34px)}}"
           ".i{animation:i 2.3s .5s cubic-bezier(.75,0,.2,1) both}@keyframes i{from{transform:rotate(-75deg)}}"
           ".z{transform-origin:640px 330px;animation:z 3.4s .5s cubic-bezier(.2,.6,.2,1) both}@keyframes z{from{transform:scale(1.14)}}"
           ".n{animation:n 2.6s .9s cubic-bezier(.2,.7,.2,1) both}@keyframes n{from{transform:translateY(120px)}}"
           ".a{opacity:0;animation:a 1.7s 2.9s both}@keyframes a{0%{opacity:0;transform:scale(1.12)}25%,75%{opacity:1;transform:none}100%{opacity:0}}"
           ".a{transform-origin:640px 240px}"
           ".l{animation:l 1.2s 2.7s both}@keyframes l{from{opacity:0;transform:translateY(10px)}}"
           ".t{animation:t 5s ease-in-out infinite}@keyframes t{50%{opacity:.25}}"
           ".u{animation:u 9s ease-in-out infinite}@keyframes u{50%{opacity:.7}}"
           ".w{animation:w 7s ease-in-out infinite}@keyframes w{50%{transform:translateX(26px);opacity:.25}}" + STILL)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {HW} {HH}" role="img" aria-label="Fabio Liang。{TAGLINE}"><style>{css}</style><defs>'
        + grad("sky", t["sky"]) + grad("m1", t["m1"]) + grad("m2", t["m2"]) + grad("m3", t["m3"]) + grad("lake", t["lake"])
        + f'<radialGradient id="glow"><stop stop-color="{t["sun"]}" stop-opacity=".75"/><stop offset=".45" stop-color="{t["sun"]}" stop-opacity=".22"/><stop offset="1" stop-color="{t["sun"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="k"><rect width="{HW}" height="{HH}" rx="12"/></clipPath></defs><g clip-path="url(#k)"><g class="z">'
        f'<g><rect width="{HW}" height="{SHORE}" fill="url(#sky)"/><g fill="#fff">{stars}</g>{sun}{land[0]}<g class="n">{title}</g>{land[1]}</g>'
        f'<rect y="{SHORE}" width="{HW}" height="{HH}" fill="url(#lake)"/>'
        f'<g opacity=".3" transform="translate(0 {SHORE * 1.6:.1f}) scale(1 -.6)">{land[0]}{land[1]}</g>'
        f'<g fill="{t["sun"]}" opacity=".6">{ripples}</g></g>'
        f'<g class="l">{text(TAGLINE, HW / 2 + 14, 514, 44, t["tag"], "sc", 5, "middle")}</g>'
        f'<path class="a" fill="none" stroke="{t["focus"]}" stroke-width="4" d="M48 142V102H88M1192 102H1232V142M1232 338V378H1192M88 378H48V338"/>'
        f'<g transform="translate({HW / 2} {HH / 2})"><g class="i">{blades}</g></g></g></svg>'
    )


DUSK = dict(focus="#7dff8a", stars=True, name="#fff3e2", sun="#ffc27a", pine="#0a0f18", tag="#fff3e2",
            sky=[(0, "#0d1730"), (.45, "#2d3f66"), (.72, "#b5614f"), (.92, "#f3a55f")],
            m1=[(0, "#4a4a69"), (1, "#a06260")], m2=[(0, "#26314c"), (1, "#5c4a5c")], m3=[(0, "#141c2d"), (1, "#1d2536")],
            lake=[(0, "#8a5450"), (.25, "#33405f"), (1, "#0d1526")])
MORNING = dict(focus="#0b7a3b", stars=False, name="#15303f", sun="#fff6dc", pine="#1f3a3d", tag="#12303c",
               sky=[(0, "#8fbfd6"), (.5, "#cfe3e4"), (.8, "#fbe3bd"), (1, "#fbd3a0")],
               m1=[(0, "#9db9c6"), (1, "#dfe0d3")], m2=[(0, "#6d95a3"), (1, "#b9ccc6")], m3=[(0, "#3f6a70"), (1, "#6c9290")],
               lake=[(0, "#e9dcc0"), (.3, "#b9d3d6"), (1, "#8dbac8")])


for file, svg in {
    "hero-light.svg": hero(MORNING),
    "hero-dark.svg": hero(DUSK),
    "frame-1-silverfix.svg": silverfix(),
    "frame-2-ship-flow.svg": ship_flow(),
    "frame-3-closer-look.svg": closer_look(),
}.items():
    (OUT / file).write_text(svg)
