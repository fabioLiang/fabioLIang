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
# Only holds the Chinese characters used below; swap in the full Noto Sans SC to change the copy.
FONTS["sc"] = TTFont(SRC / "noto-sans-sc-subset.woff2")
TAGLINE = "拍照，也写软件。"

# One frame of film: a wide picture between two rows of perforations.
W, PX, PY, PW, PH = 1280, 20, 46, 1240, 480
H = PH + 2 * PY
BASE, EDGE = "#2a2723", "#f0b35a"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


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


def film(number, name, css, picture):
    """Film base with real holes, so the page shows through in either theme."""
    d = f"M0 0H{W}V{H}H0Z"
    for y in (20, H - 38):
        for i in range(32):
            x = 9 + i * 40
            d += (f"M{x + 4} {y}h14a4 4 0 0 1 4 4v10a4 4 0 0 1 -4 4h-14"
                  f"a4 4 0 0 1 -4 -4v-10a4 4 0 0 1 4 -4Z")
    marks = "".join(text(s, x, 15, 14, EDGE, 600) for s, x in (
        (str(number), PX), (name, 360), (f"{number}A", 680), (name, 1000)))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{name}"><style>{css}{STILL}</style>'
        f'<path fill="{BASE}" fill-rule="evenodd" d="{d}"/>{marks}'
        f'<clipPath id="p"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="3"/></clipPath>'
        f'<g clip-path="url(#p)"><g transform="translate({PX} {PY})">{picture}</g></g></svg>'
    )


def jpg(file):
    return "data:image/jpeg;base64," + base64.b64encode((SRC / file).read_bytes()).decode()


def silverfix():
    """A drifting wall of real SilverFix exports."""
    shots = [("centered-blur", 660), ("split-bar", 271), ("film-35mm", 551), ("liquid-glass", 293),
             ("palette-bar", 566), ("color-walk", 437), ("v3-freeform", 623)]
    h, gap = 400, 34
    symbols, uses, x = "", "", 0
    for i, (name, w440) in enumerate(shots):
        w = round(w440 * h / 440)
        symbols += f'<image id="s{i}" width="{w}" height="{h}" href="{jpg(f"silverfix-{name}.jpg")}"/>'
        uses += f'<rect x="{x + 7}" y="10" width="{w}" height="{h}" fill="#000" opacity=".4"/><use href="#s{i}" x="{x}"/>'
        x += w + gap
    css = f".m{{animation:m 48s linear infinite}}@keyframes m{{to{{transform:translateX(-{x}px)}}}}"
    return film(1, "SilverFix", css, (
        f'<defs>{symbols}<g id="wall">{uses}</g><linearGradient id="fade"><stop stop-color="#1c1d1f"/><stop offset=".3" stop-color="#1c1d1f" stop-opacity=".94"/>'
        f'<stop offset=".5" stop-color="#1c1d1f" stop-opacity="0"/></linearGradient></defs><rect width="{PW}" height="{PH}" fill="#1c1d1f"/>'
        f'<g transform="translate(150 36) rotate(-3 500 200)"><g class="m"><use href="#wall"/><use href="#wall" x="{x}"/></g></g>'
        f'<rect width="{PW}" height="{PH}" fill="url(#fade)"/>'
        + text("SilverFix", 40, 236, 84, "#f4efe6", 600, -2)
        + text("一张照片，八种边框引擎", 44, 290, 27, "#cfc8bc", "sc", 1)
    ))


def ship_flow():
    """Cyanotype of one run: a prompt, three planning steps, parallel workers, a gate, a release."""
    ink, hot, blue = "#e9f1f5", "#ffc46b", "#17476f"
    T = 12  # seconds per run
    css, out = "", ""

    def lit(key, start, prop, off, on):
        return (f".{key}{{animation:{key} {T}s linear infinite}}@keyframes {key}{{0%,{start}%{{{prop}:{off}}}"
                f"{start + 2}%,94%{{{prop}:{on}}}98%,100%{{{prop}:{off}}}}}")

    grid = "".join(f"M{x} 0V{PH}" for x in range(0, PW, 40)) + "".join(f"M0 {y}H{PW}" for y in range(0, PH, 40))
    out += f'<rect width="{PW}" height="{PH}" fill="{blue}"/><path stroke="#fff" stroke-opacity=".07" d="{grid}"/>'
    mid = 226
    # planning steps
    out += f'<path stroke="{ink}" stroke-opacity=".5" stroke-width="3" d="M540 {mid}H760"/>'
    for i, (label, x) in enumerate((("Grill", 540), ("Plan", 640), ("Goal", 740))):
        css += lit(f"p{i}", 16 + i * 7, "fill", blue, hot)
        out += (f'<circle class="p{i}" cx="{x}" cy="{mid}" r="17" fill="{blue}" stroke="{ink}" stroke-width="3"/>'
                + text(label, x, mid + 54, 23, ink, anchor="middle"))
    # workers
    names = ("core-worker", "ui-worker", "docs-worker", "assets-data-worker", "desktop-worker")
    for i, label in enumerate(names):
        y = 58 + i * 84
        start, end = 38 + i * 1.5, 56 + (i * 7 % 5) * 2.5
        css += (f".k{i}{{transform-origin:836px 0;animation:k{i} {T}s linear infinite}}@keyframes k{i}{{0%,{start}%{{transform:scaleX(0)}}"
                f"{end}%,94%{{transform:scaleX(1);opacity:1}}98%{{transform:scaleX(1);opacity:0}}100%{{transform:scaleX(0);opacity:0}}}}")
        out += (f'<path fill="none" stroke="{ink}" stroke-opacity=".5" stroke-width="3" d="M757 {mid}C800 {mid} 790 {y} 836 {y}M1030 {y}C1076 {y} 1060 {mid} 1100 {mid}"/>'
                f'<rect x="836" y="{y - 23}" width="194" height="46" fill="{blue}"/><rect class="k{i}" x="836" y="{y - 23}" width="194" height="46" fill="{hot}" fill-opacity=".38"/>'
                f'<rect x="836" y="{y - 23}" width="194" height="46" fill="none" stroke="{ink}" stroke-width="2"/>'
                + text(label, 933, y + 7, 19, ink, anchor="middle"))
    # gate and release
    css += lit("q", 70, "stroke", ink, hot) + lit("z", 78, "fill", blue, hot)
    css += (f".o{{transform-origin:1184px {mid}px;opacity:0;animation:o {T}s ease-out infinite}}"
            "@keyframes o{0%,78%{opacity:0;transform:scale(.4)}80%{opacity:.9;transform:scale(1)}92%,100%{opacity:0;transform:scale(2.6)}}")
    out += (f'<path stroke="{ink}" stroke-opacity=".5" stroke-width="3" d="M1100 {mid}H1166"/><path class="q" stroke="{ink}" stroke-width="9" d="M1104 {mid - 44}V{mid + 44}"/>'
            f'<circle class="o" cx="1184" cy="{mid}" r="22" fill="none" stroke="{hot}" stroke-width="3"/>'
            f'<circle class="z" cx="1184" cy="{mid}" r="20" fill="{blue}" stroke="{ink}" stroke-width="3"/>'
            + text("QA", 1104, mid + 78, 23, ink, anchor="middle") + text("Release", 1184, mid + 54, 23, ink, anchor="middle"))
    # the prompt types itself
    css += f".y{{animation:y {T}s steps(34) infinite}}@keyframes y{{0%{{transform:translateX(0)}}14%,96%{{transform:translateX(440px)}}100%{{transform:translateX(440px)}}}}"
    out += (text("ship-flow", 40, 206, 84, "#f7fafb", 600, -2) + text("从一个想法，到正式发布", 44, 260, 27, "#c9dbe6", "sc", 1)
            + f'<rect x="40" y="300" width="420" height="52" fill="#0e3151"/>' + text("Use ship-flow to build my idea", 60, 333, 21, hot)
            + f'<clipPath id="c"><rect x="56" y="304" width="400" height="44"/></clipPath><g clip-path="url(#c)">'
            f'<g class="y" transform="translate(440 0)"><rect x="58" y="304" width="440" height="44" fill="#0e3151"/><rect x="58" y="312" width="11" height="27" fill="{hot}"/></g></g>')
    return film(2, "ship-flow", css, out)


def closer_look():
    """Real screens of the portfolio: title, covers waking up under the pointer, film."""
    n, T = 6, 18
    css, out = "", ""
    for i in range(n):  # each screen fades in over the previous one, then the first fades back in on top
        a = i * 100 / n
        if i:
            css += f".x{i}{{opacity:0;animation:x{i} {T}s linear infinite}}@keyframes x{i}{{0%,{a - 3:.1f}%{{opacity:0}}{a:.1f}%,97%{{opacity:1}}100%{{opacity:0}}}}"
        out += f'<image class="x{i}" width="{PW}" height="{PH}" href="{jpg(f"closer-look-{i}.jpg")}"/>'
    return film(3, "Closer Look", css, out)


def toolbox():
    """A focus ring that turns to one tool after another."""
    tools = ["TypeScript", "React", "Rust", "Tauri", "Canvas", "Web Workers", "Vite", "Shell"]
    gap, n, T, h = 320, len(tools), 24, 200
    stops = "".join(f"{(i + .72) * 100 / n:.2f}%{{transform:translateX(-{i * gap}px)}}{(i + 1) * 100 / n:.2f}%{{transform:translateX(-{(i + 1) * gap}px)}}" for i in range(n))
    css = f".r{{animation:r {T}s cubic-bezier(.6,0,.2,1) infinite}}@keyframes r{{0%{{transform:none}}{stops}}}"
    span = gap * n
    ribs = "".join(f'<rect x="{x}" y="0" width="13" height="46" rx="3"/>' for x in range(-gap * 3, span + gap * 3, 20))
    ticks = "".join(f'<rect x="{x - (1.5 if x % gap == 0 else 1)}" y="{146 - (18 if x % gap == 0 else 9)}" width="{3 if x % gap == 0 else 2}" height="{18 if x % gap == 0 else 9}"/>'
                    for x in range(-gap * 3, span + gap * 3, 32))
    words = "".join(text(tools[i % n], i * gap, 108, 40, "#f4efe6", 600, anchor="middle") for i in range(-3, n + 3))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{", ".join(tools)}"><style>{css}{STILL}</style><defs>'
        '<linearGradient id="b" x2="0" y2="1"><stop stop-color="#101011"/><stop offset=".3" stop-color="#2d2c2e"/><stop offset=".55" stop-color="#232224"/><stop offset="1" stop-color="#0c0c0d"/></linearGradient>'
        '<linearGradient id="e"><stop stop-color="#0c0c0d"/><stop offset=".3" stop-color="#0c0c0d" stop-opacity="0"/><stop offset=".7" stop-color="#0c0c0d" stop-opacity="0"/><stop offset="1" stop-color="#0c0c0d"/></linearGradient>'
        f'<clipPath id="k"><rect width="{W}" height="{h}" rx="10"/></clipPath></defs><g clip-path="url(#k)"><rect width="{W}" height="{h}" fill="url(#b)"/>'
        f'<g transform="translate({W // 2} 0)"><g class="r"><g fill="#3d3b3e">{ribs}</g>{words}<g fill="#a8a29a">{ticks}</g></g></g>'
        f'<rect y="150" width="{W}" height="2" fill="#000"/><path fill="#e8402c" d="M{W // 2 - 13} 180L{W // 2} 156L{W // 2 + 13} 180Z"/><rect width="{W}" height="{h}" fill="url(#e)"/></g></svg>'
    )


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
    if t["stars"]:  # a meteor every so often
        extra = ('<g transform="translate(330 30) rotate(24)"><rect class="q" width="150" height="2.5" rx="1" fill="url(#tail)"/></g>'
                 '<g transform="translate(900 20) rotate(30)"><rect class="q q2" width="110" height="2" rx="1" fill="url(#tail)"/></g>')
    else:  # a few birds
        extra = '<g class="q3" fill="none" stroke="#15303f" stroke-width="3" stroke-linecap="round">' + "".join(
            f'<path d="M{x} {y}q{w} {-w * .8} {2 * w} 0q{w} {-w * .8} {2 * w} 0"/>' for x, y, w in ((0, 60, 9), (52, 40, 7), (70, 82, 8), (118, 62, 6))) + "</g>"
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
           ".w{animation:w 7s ease-in-out infinite}@keyframes w{50%{transform:translateX(26px);opacity:.25}}"
           ".q{opacity:0;animation:q 11s 5s ease-in infinite}.q2{animation-delay:10s}@keyframes q{0%{opacity:0;transform:translateX(-80px)}3%{opacity:1}8%,100%{opacity:0;transform:translateX(430px)}}"
           ".q3{transform:translate(180px,0);animation:q3 46s linear infinite}@keyframes q3{from{transform:translate(-160px,40px)}to{transform:translate(1300px,-20px)}}" + STILL)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {HW} {HH}" role="img" aria-label="Fabio Liang。{TAGLINE}"><style>{css}</style><defs>'
        + grad("sky", t["sky"]) + grad("m1", t["m1"]) + grad("m2", t["m2"]) + grad("m3", t["m3"]) + grad("lake", t["lake"])
        + '<linearGradient id="tail"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
        + f'<radialGradient id="glow"><stop stop-color="{t["sun"]}" stop-opacity=".75"/><stop offset=".45" stop-color="{t["sun"]}" stop-opacity=".22"/><stop offset="1" stop-color="{t["sun"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="k"><rect width="{HW}" height="{HH}" rx="12"/></clipPath></defs><g clip-path="url(#k)"><g class="z">'
        f'<g><rect width="{HW}" height="{SHORE}" fill="url(#sky)"/><g fill="#fff">{stars}</g>{extra}{sun}{land[0]}<g class="n">{title}</g>{land[1]}</g>'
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
    "silverfix.svg": silverfix(),
    "ship-flow.svg": ship_flow(),
    "closer-look.svg": closer_look(),
    "toolbox.svg": toolbox(),
}.items():
    (OUT / file).write_text(svg)
