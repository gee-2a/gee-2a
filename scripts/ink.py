"""Shared drawing helpers. Text is drawn as outlines, so the art looks the same everywhere."""
import json
import math
import random
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
ASSETS = HERE.parent / "assets"
GLYPHS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

NIGHT, FOREST, MOSS = "#0b0f0d", "#13291e", "#2b523c"
BURGUNDY, GOLD, GILT = "#5e1a26", "#c9a24b", "#f0dba0"
CREAM, PARCHMENT, INK = "#efe3c8", "#dcc899", "#3a2417"
CRIMSON, OXBLOOD, EMBER = "#8f1f2e", "#1d0a0e", "#ffb45a"


class Canvas:
    def __init__(self, width, height, title, seed=7):
        self.w, self.h, self.title = width, height, title
        self.defs, self.body, self.css, self.used = [], [], [], {}
        self.rng = random.Random(seed)

    def add(self, *parts):
        self.body.extend(parts)

    def width(self, s, font, size, track=0):
        return sum(GLYPHS[font][c][0] + track for c in s) * size / 1000

    def letters(self, s, font, size, track):
        """Return the glyph tags for a line, drawn at 1000 units per em, and its width."""
        out, pen = [], 0
        for c in s:
            advance, path = GLYPHS[font][c]
            if path:
                key = self.used.setdefault((font, c), f"g{len(self.used)}")
                out.append(f'<use href="#{key}" x="{round(pen)}"/>')
            pen += advance + track
        return "".join(out), self.width(s, font, size, track) - track * size / 1000

    def text(self, x, y, s, font="body", size=30, fill=CREAM, anchor="middle", track=0, extra=""):
        """Draw a line of text. `track` is letter spacing in thousandths of the size."""
        tags, total = self.letters(s, font, size, track)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 1000:.4f})" fill="{fill}" {extra}>{tags}</g>')

    def raised(self, x, y, s, font="deco", size=60, anchor="middle", depth=5, side="#5a3a10", face="gilt", glint=9, delay=0):
        """Raised lettering: dark sides, a lit metal face and a slow glint of light."""
        tags, total = self.letters(s, font, size, 0)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        n, k = len(self.defs), size / 1000
        if face == "gilt":
            self.gradient(f"face{n}", (0, "#fff0bf", 1), (.45, "#e2b856", 1), (.55, "#c08f38", 1), (1, "#f0cf80", 1), box=(0, -720, 0, 120))
        else:
            self.gradient(f"face{n}", (0, "#8c2636", 1), (1, "#4c121d", 1), box=(0, -720, 0, 120))
        self.defs.append(f'<g id="w{n}">{tags}</g>')
        at = lambda dy: f'<use href="#w{n}" transform="translate({x:.1f} {y + dy:.1f}) scale({k:.4f})"/>'
        shadow, drop = (.45, depth + 4) if face == "gilt" else (.2, depth + 1)
        self.add(f'<g fill="#000" opacity="{shadow}">{at(drop)}</g>',
                 f'<g fill="{side}">{"".join(at(d) for d in range(depth, 0, -1))}</g>',
                 f'<g fill="url(#face{n})">{at(0)}</g>')
        if glint:
            shapes = tags.replace("<use ", f'<use transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" ')
            self.gradient(f"ray{n}", (0, "#fff", 0), (.5, "#fff8dd", .85), (1, "#fff", 0), vertical=False)
            self.defs.append(f'<clipPath id="c{n}">{shapes}</clipPath>')
            travel = total + 260
            self.css.append(f".gl{n}{{animation:gl{n} {glint}s ease-in-out {delay}s infinite}}@keyframes gl{n}{{0%,55%{{transform:translateX(0)}}85%,100%{{transform:translateX({travel:.0f}px)}}}}")
            self.add(f'<g clip-path="url(#c{n})"><rect class="gl{n}" x="{x - 180:.0f}" y="{y - size:.0f}" width="120" height="{size * 1.4:.0f}" fill="url(#ray{n})"/></g>')

    def gradient(self, key, *stops, radial=False, vertical=True, box=None):
        tag = "radialGradient" if radial else "linearGradient"
        axis = "" if radial else (' x2="0" y2="1"' if vertical else "")
        if box:
            axis = ' gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s"' % box
        inner = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<{tag} id="{key}"{axis}>{inner}</{tag}>')

    def stars(self, n, x0, y0, x1, y1, twinkle=12):
        for i in range(n):
            x, y, r = self.rng.uniform(x0, x1), self.rng.uniform(y0, y1), self.rng.uniform(.6, 2)
            live = f' class="tw" style="animation-delay:-{self.rng.uniform(0, 5):.1f}s"' if i < twinkle else ""
            self.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r + (.7 if live else 0):.1f}" fill="{GILT}" opacity="{self.rng.uniform(.3, .9):.2f}"{live}/>')
        if twinkle:
            self.css.append(".tw{animation:tw 5s ease-in-out infinite}@keyframes tw{50%{opacity:.1}}")

    def glow(self, x, y, r, strength=.5, color=EMBER, seconds=0, squash=1.0):
        """Soft pool of light. Give `seconds` to make it breathe like a candle."""
        key = "gw" + color.strip("#")
        if not any(f'id="{key}"' in d for d in self.defs):
            self.gradient(key, (0, color, 1), (.35, color, .42), (1, color, 0), radial=True)
        live = ""
        if seconds:
            self.css.append(".br{animation:br 5s ease-in-out infinite}@keyframes br{0%,100%{opacity:1}30%{opacity:.72}46%{opacity:.92}68%{opacity:.62}}")
            live = f' class="br" style="animation-duration:{seconds}s;animation-delay:-{self.rng.uniform(0, seconds):.1f}s"'
        self.add(f'<g opacity="{strength}"><ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * squash:.0f}" fill="url(#{key})"{live}/></g>')

    def candle(self, x, y, h, size=1.0, seconds=7):
        """A floating candle: rounded wax, melted rim, two-tone flame and its own light."""
        if not any('id="wax"' in d for d in self.defs):
            self.gradient("wax", (0, "#8d6a45", 1), (.3, "#fff1d2", 1), (.6, "#ecd3a3", 1), (1, "#7a5636", 1), vertical=False)
            self.gradient("fl", (0, "#ff9a2e", .9), (.55, "#ffd36e", 1), (1, "#fffbe6", 1))
        self.css.append(".bob{animation:bob 7s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-10px)}}"
                        ".fl{transform-box:fill-box;transform-origin:50% 100%;animation:fl 2.6s ease-in-out infinite}"
                        "@keyframes fl{0%,100%{transform:scale(1)}22%{transform:scale(.9,1.12) skewX(3deg)}48%{transform:scale(1.06,.9) skewX(-4deg)}74%{transform:scale(.95,1.06)}}")
        delay = self.rng.uniform(0, seconds)
        self.add(f'<g transform="translate({x} {y}) scale({size})"><g class="bob" style="animation-duration:{seconds}s;animation-delay:-{delay:.1f}s">')
        self.glow(0, -14, 58, .5, EMBER, 4)
        self.add(f'<path d="M-6 0V{h}Q0 {h + 4} 6 {h}V0Z" fill="url(#wax)"/><path d="M-6 0q1 9 2.5 13q1.5-6 2-10z" fill="#fff6df"/>'
                 f'<ellipse rx="6" ry="2.2" fill="#ffe9b8"/><path d="M0 0v-5" stroke="#3a2417" stroke-width="1.5"/>'
                 f'<g class="fl" style="animation-delay:-{delay:.1f}s"><path d="M0-27Q9-11 0-3Q-9-11 0-27Z" fill="url(#fl)"/><path d="M0-15Q3.5-8 0-4Q-3.5-8 0-15Z" fill="#fffdf2"/></g></g></g>')

    def embers(self, n, x0, y0, x1, y1, rise=120, color=GILT):
        """Tiny sparks of magic that drift upward and fade."""
        self.css.append(f".em{{opacity:0;animation:em 8s linear infinite}}@keyframes em{{0%{{opacity:0;transform:translate(0,0)}}15%{{opacity:.9}}60%{{opacity:.55;transform:translate(14px,-{rise * .6:.0f}px)}}100%{{opacity:0;transform:translate(-6px,-{rise}px)}}}}")
        for i in range(n):
            x, y, r, t = self.rng.uniform(x0, x1), self.rng.uniform(y0, y1), self.rng.uniform(1.2, 2.8), self.rng.uniform(6, 12)
            self.add(f'<circle class="em" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{(color, EMBER)[i % 3 == 0]}" style="animation-duration:{t:.1f}s;animation-delay:-{self.rng.uniform(0, t):.1f}s"/>')

    def orbit(self, rx, ry, front, y=0, seconds=9):
        """Half of a ring of lights. Draw the back half, then the object, then the front half."""
        self.css.append(f".ob{{animation:ob {seconds}s linear infinite}}@keyframes ob{{to{{stroke-dashoffset:-100}}}}")
        half = f"M{-rx} {y}A{rx} {ry} 0 0 {0 if front else 1} {rx} {y}"
        n = len(self.defs)
        self.defs.append(f'<clipPath id="o{n}"><rect x="{-rx - 9}" y="{y if front else y - ry - 9}" width="{2 * rx + 18}" height="{ry + 9}"/></clipPath>')
        ring = f'<ellipse cy="{y}" rx="{rx}" ry="{ry}" pathLength="100" fill="none"'
        self.add(f'<path d="{half}" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="{.6 if front else .25}"/>',
                 f'<g clip-path="url(#o{n})" opacity="{1 if front else .5}">{ring} stroke="{EMBER}" stroke-width="{11 if front else 8}" stroke-linecap="round" stroke-dasharray=".01 19.99" opacity=".3" class="ob"/>'
                 f'{ring} stroke="#fff3cf" stroke-width="{5 if front else 3.5}" stroke-linecap="round" stroke-dasharray=".01 19.99" class="ob"/></g>')

    def spark(self, x, y, r, fill=GOLD, extra=""):
        k = r * .16
        self.add(f'<path d="M{x} {y - r}Q{x + k} {y - k} {x + r} {y}Q{x + k} {y + k} {x} {y + r}Q{x - k} {y + k} {x - r} {y}Q{x - k} {y - k} {x} {y - r}Z" fill="{fill}" {extra}/>')

    def frame(self, inset=16, color=GOLD, corner=46):
        """Double rule with book-cover corner pieces."""
        a, b, w, h = inset, inset + 8, self.w, self.h
        self.add(f'<rect x="{a}" y="{a}" width="{w - 2 * a}" height="{h - 2 * a}" rx="6" fill="none" stroke="{color}" stroke-width="2.5"/>',
                 f'<rect x="{b}" y="{b}" width="{w - 2 * b}" height="{h - 2 * b}" rx="3" fill="none" stroke="{color}" stroke-width="1" opacity=".6"/>')
        c = corner
        d = f"M{b} {b + c}Q{b + c * .35} {b + c * .35} {b + c} {b}M{b} {b + c * .6}Q{b + c * .5} {b + c * .5} {b + c * .6} {b}"
        dot = f'<circle cx="{b + c * .2:.1f}" cy="{b + c * .2:.1f}" r="{c * .08:.1f}" fill="{color}" stroke="none"/>'
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            self.add(f'<g transform="translate({0 if sx > 0 else w} {0 if sy > 0 else h}) scale({sx} {sy})" fill="none" stroke="{color}" stroke-width="2"><path d="{d}"/>{dot}</g>')

    def rule(self, cx, y, half, color=GOLD):
        self.add(f'<path d="M{cx - half} {y}H{cx - 22}M{cx + 22} {y}H{cx + half}" stroke="{color}" stroke-width="2"/>')
        self.spark(cx, y, 13, color)

    def save(self, name):
        glyphs = "".join(f'<path id="{k}" d="{GLYPHS[f][c][1]}"/>' for (f, c), k in self.used.items())
        css = "".join(dict.fromkeys(self.css))
        if css:
            css = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">'
               f"<title>{escape(self.title)}</title>{css}<defs>{''.join(self.defs)}{glyphs}</defs>{''.join(self.body)}</svg>\n")
        ASSETS.mkdir(exist_ok=True)
        (ASSETS / name).write_text(svg, encoding="utf-8")


def footprint(x, y, angle, left, fill=INK, extra=""):
    """One shoe print pointing along `angle` degrees (0 is right)."""
    side = -9 if left else 9
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({angle:.0f}) translate(0 {side})"><g fill="{fill}" {extra}>'
            '<ellipse cx="5" cy="0" rx="9" ry="5"/><ellipse cx="-11" cy="0" rx="4.5" ry="4"/></g></g>')


def trail(c, points, fill=INK, seconds=9):
    """Footprints that appear one after another along a list of points."""
    c.css.append(f".st{{animation:st {seconds}s linear infinite}}@keyframes st{{0%{{opacity:0}}4%,45%{{opacity:.85}}70%,100%{{opacity:0}}}}")
    for i, (x, y) in enumerate(points):
        nx, ny = points[min(i + 1, len(points) - 1)]
        px, py = points[max(i - 1, 0)]
        angle = math.degrees(math.atan2(ny - py, nx - px))
        # A negative delay keeps the trail part-drawn from the very first frame.
        delay = i * seconds * .5 / len(points) - seconds
        c.add(footprint(x, y, angle, i % 2 == 0, fill, f'class="st" style="animation-delay:{delay:.2f}s"'))
