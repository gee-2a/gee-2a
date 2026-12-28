"""Draw the fixed artwork. Edit the words below, then run: python scripts/draw_art.py"""
import math

from ink import BURGUNDY, CREAM, CRIMSON, EMBER, GILT, GOLD, INK, OXBLOOD, PARCHMENT, Canvas, trail

BLACK = "#090506"


def ground(c, top, bottom, radius=14):
    c.gradient("bg", (0, top, 1), (1, bottom, 1))
    c.add(f'<rect width="{c.w}" height="{c.h}" rx="{radius}" fill="url(#bg)"/>')


def entrance():
    c = Canvas(1000, 640, "A castle at night under floating candles", seed=11)
    c.gradient("sky", (0, "#07060c", 1), (.42, "#1b0b14", 1), (.72, "#4a1720", 1), (.9, "#8a3a22", 1), (1, "#3a1412", 1))
    c.gradient("moon", (0, "#fffbe8", 1), (.6, "#f6e2ae", 1), (1, "#cf9d5c", 1), radial=True)
    c.gradient("far", (0, "#2a0f16", 1), (.4, "#5a2226", 1), (1, "#1c0a0f", 1), vertical=False)
    c.gradient("near", (0, "#050304", 1), (.34, "#2c1216", 1), (.62, "#120809", 1), (1, "#040203", 1), vertical=False)
    c.gradient("mist", (0, "#e8a878", .34), (1, "#e8a878", 0), radial=True)
    c.gradient("vig", (.55, "#000", 0), (1, "#000", .42), radial=True)
    c.gradient("tail", (0, "#ffe7a8", 0), (1, "#fff6d8", 1), vertical=False)
    c.add('<clipPath id="book"><rect width="1000" height="640" rx="14"/></clipPath><g clip-path="url(#book)">',
          '<rect width="1000" height="640" fill="url(#sky)"/>')
    c.stars(110, 20, 20, 980, 400, 18)
    c.glow(500, 452, 290, .7, "#ffcf86", 9)
    c.add('<circle cx="500" cy="452" r="88" fill="url(#moon)"/>',
          '<g fill="#b98549" opacity=".35"><circle cx="455" cy="425" r="15"/><circle cx="545" cy="405" r="9"/><circle cx="552" cy="446" r="17"/></g>')
    # A rider crosses the moon now and then.
    c.css.append(".ride{animation:ride 24s linear infinite}@keyframes ride{0%{transform:translate(-40px,470px)}48%,100%{transform:translate(1060px,330px)}}")
    c.add(f'<g class="ride" style="transform:translate(-60px,470px)"><g transform="rotate(-7) scale(.9)" fill="{BLACK}"><path d="M-24 6L34-1l1 3L-24 9Z"/><path d="M-22 7l-24-6 5 7-7 3 8 2-4 6z"/>'
          '<path d="M-14 5Q-12-12 4-16L14-3 20 1 10 4 4-4 0 6Z"/><path d="M2-14Q-16-14-30-2Q-14-3-4 2Z"/><circle cx="9" cy="-20" r="5"/></g></g>')
    # Distance: the hills and the far towers drift a little slower than the castle.
    c.css.append(".far{animation:far 18s ease-in-out infinite}@keyframes far{0%,100%{transform:translateX(-7px)}50%{transform:translateX(7px)}}")
    c.add('<g class="far"><path d="M-20 560Q130 480 260 530T520 520T780 515T1020 545V640H-20Z" fill="#341219"/>')

    def tower(x, y, w, roof, fill, windows=2, flag=False):
        c.add(f'<g fill="url(#{fill})"><path d="M{x} {y}h{w}V640h-{w}z"/><path d="M{x - 5} {y}h{w + 10}L{x + w / 2} {y - roof}Z"/><path d="M{x - 5} {y}h{w + 10}v7H{x - 5}z"/></g>')
        c.add(f'<path d="M{x + w * .36:.0f} {y - 1}L{x + w / 2} {y - roof}" stroke="#d98a52" stroke-width="1.2" opacity=".5"/>')
        if flag:
            c.css.append(".flag{transform-box:fill-box;transform-origin:0 50%;animation:flag 3s ease-in-out infinite}@keyframes flag{50%{transform:scaleX(.78) skewY(7deg)}}")
            c.add(f'<path d="M{x + w / 2} {y - roof + 4}v-28" stroke="{BLACK}" stroke-width="2"/><path class="flag" d="M{x + w / 2} {y - roof - 24}q10-5 24 2l-7 5l7 6q-14-5-24 0z" fill="{CRIMSON}"/>')
        for i in range(windows):
            wy = y + 24 + i * 30
            live = ' class="lit" style="animation-delay:-%.1fs"' % c.rng.uniform(0, 6) if c.rng.random() < .4 else ""
            c.glow(x + w / 2, wy + 6, 19, .38)
            c.add(f'<path d="M{x + w / 2 - 4} {wy + 13}v-9q4-8 8 0v9z" fill="#ffc865"{live}/>')

    c.css.append(".lit{animation:lit 6s ease-in-out infinite}@keyframes lit{0%,100%{opacity:1}45%{opacity:.35}55%{opacity:.9}}")
    for x, y, w, r in ((250, 500, 30, 48), (330, 470, 34, 62), (420, 452, 30, 70), (560, 446, 32, 74), (655, 474, 32, 58), (735, 505, 28, 44)):
        tower(x, y, w, r, "far", 1)
    c.add("</g>")

    def mist(y, rx, seconds, opacity):
        c.css.append(".mist{animation:mist 30s ease-in-out infinite}@keyframes mist{0%,100%{transform:translateX(-90px)}50%{transform:translateX(90px)}}")
        c.add(f'<g opacity="{opacity}"><g class="mist" style="animation-duration:{seconds}s"><ellipse cx="260" cy="{y}" rx="{rx}" ry="34" fill="url(#mist)"/><ellipse cx="760" cy="{y + 8}" rx="{rx + 40}" ry="30" fill="url(#mist)"/></g></g>')

    mist(545, 300, 34, .9)
    c.add(f'<path d="M285 640V556h20v-9h14v9h20v-9h14v9h20v-9h14v9h20v-9h14v-46h154v46h14v9h20v-9h14v9h20v-9h14v9h20V640Z" fill="{BLACK}"/>')
    for args in ((270, 530, 40, 66, 2), (362, 512, 34, 72, 3), (440, 490, 36, 84, 3), (478, 466, 44, 104, 4, True),
                 (526, 494, 34, 78, 3), (610, 508, 38, 76, 3), (694, 536, 38, 60, 2)):
        tower(*args[:4], "near", args[4], len(args) > 5)
    c.add(f'<path d="M0 604Q120 566 250 592T500 598T760 590T1000 580V640H0Z" fill="{BLACK}"/>')
    c.glow(500, 604, 80, .5, EMBER, 5, .45)
    c.add('<path d="M489 611V594q11-18 22 0V611Z" fill="#ffc865"/>')
    for x, h in ((40, 66), (72, 90), (110, 60), (150, 48), (832, 50), (872, 72), (912, 98), (952, 66)):
        c.add(f'<path d="M{x} {612 - h}l{h * .24:.0f} {h}h-{h * .48:.0f}z" fill="{BLACK}"/>')
    mist(606, 340, 26, .5)
    c.add('<rect width="1000" height="640" fill="url(#vig)"/>')
    c.embers(16, 180, 470, 820, 610, 190)
    # Far candles are small and slow. Near ones are large and drift more.
    for x, y, h, size, seconds in ((206, 356, 26, .6, 9), (300, 392, 24, .55, 10), (704, 388, 24, .55, 9.5), (798, 352, 26, .6, 10.5),
                                   (118, 366, 32, .95, 7.5), (246, 452, 28, .85, 8), (756, 448, 28, .85, 7), (884, 372, 32, .95, 8),
                                   (62, 442, 40, 1.35, 6), (938, 436, 40, 1.35, 6.6), (58, 268, 30, .8, 8.5), (944, 262, 30, .8, 7.8)):
        c.candle(x, y, h, size, seconds)
    # A spell arcs over the castle.
    c.css.append(".cast{animation:cast 13s ease-in infinite;opacity:0}@keyframes cast{0%,58%{stroke-dashoffset:18;opacity:0}60%{opacity:1}76%{stroke-dashoffset:-100;opacity:1}78%,100%{stroke-dashoffset:-100;opacity:0}}")
    arc = 'd="M330 600Q300 330 520 348T905 226" pathLength="100" fill="none" stroke-linecap="round" class="cast"'
    c.add(f'<path {arc} stroke="{EMBER}" stroke-width="9" stroke-dasharray="16 200" stroke-opacity=".3"/>',
          f'<path {arc} stroke="#fff3cf" stroke-width="2.5" stroke-dasharray="16 200"/>',
          "</g>")
    c.text(500, 96, "“I solemnly swear that I am up to no good.”", "ital", 43, GILT)
    c.raised(500, 192, "Sri Geetanjali Kota", size=76, depth=6, glint=10)
    c.rule(500, 232, 300)
    c.text(500, 281, "A Developer Exploring the Magic of AI,", "body", 36)
    c.text(500, 323, "Software Engineering & Intelligent Systems.", "body", 36)
    c.frame()
    c.save("entrance.svg")


def plates():
    """Chapter headings, like the title strips in an old spell book."""
    chapters = [("One", "The Wizard Behind the Wand"), ("Two", "The Sorting"), ("Three", "Magical Skill Arsenal"),
                ("Four", "Magical Artifacts"), ("Five", "The Marauder’s Map"), ("Six", "Current Quest"), ("Seven", "Owl Post")]
    for i, (number, title) in enumerate(chapters):
        c = Canvas(1000, 150, f"Chapter {number}: {title}", seed=20 + i)
        ground(c, *(("#6d1c2a", "#2c0c13") if i % 2 else ("#331016", "#0d0608")), radius=10)
        c.glow(30, 75, 190, .42, EMBER, 4.5, .8)
        c.glow(970, 75, 190, .42, EMBER, 5.5, .8)
        c.stars(14, 30, 20, 970, 130, 0)
        c.frame(10, corner=30)
        c.text(500, 54, f"CHAPTER {number.upper()}", "caps", 25, GILT, track=220)
        c.raised(500, 112, title, size=50, depth=4, glint=11, delay=i * .7)
        c.embers(7, 40, 70, 960, 130, 80)
        c.save(f"chapter-{i + 1}.svg")


def lion(c, x, y, s):
    """Heraldic lion's head, built from two rings of mane."""
    c.gradient("mane", (0, "#dc9b42", 1), (1, "#91501a", 1))
    c.gradient("mane2", (0, "#9c5820", 1), (1, "#57240e", 1))
    c.gradient("mane3", (0, "#f7d687", 1), (1, "#c5812f", 1))
    c.gradient("face", (0, "#ffe6a6", 1), (1, "#d99a45", 1))
    c.css.append(".mane{animation:mane 8s ease-in-out infinite}@keyframes mane{50%{transform:rotate(1.6deg) scale(1.025)}}.mane.b{animation-direction:reverse;animation-duration:10s}")
    edge = 'stroke="#4a1f0e" stroke-width="2.2" stroke-linejoin="round"'

    def ring(n, rx, ry, top, bottom, width, fill, name):
        locks = ""
        for i in range(n):
            a = math.tau * (i + .5) / n  # 0 is straight up
            low = (1 - math.cos(a)) / 2
            side = math.sin(a)
            bx, by = rx * side, -ry * math.cos(a) + 4
            reach = (top + (bottom - top) * low) * (1 if i % 2 else .86)
            # Locks point outward, then fall toward the chest.
            dx, dy = side * (1 - .35 * low), -math.cos(a) + .75 * abs(side)
            size = math.hypot(dx, dy) or 1
            dx, dy = dx / size, dy / size
            tx, ty = bx + dx * reach, by + dy * reach + 6
            px, py = -dy * width, dx * width
            bend = 9 * (1 if side >= 0 else -1)
            locks += (f'<path d="M{bx - px:.0f} {by - py:.0f}Q{(bx + tx) / 2 - px + bend:.0f} {(by + ty) / 2 - py:.0f} {tx:.0f} {ty:.0f}'
                      f'Q{(bx + tx) / 2 + px * 1.1 + bend:.0f} {(by + ty) / 2 + py * 1.1:.0f} {bx + px:.0f} {by + py:.0f}Z"/>')
        c.add(f'<g class="mane {name}" fill="url(#{fill})" {edge}>{locks}</g>')

    c.add(f'<g transform="translate({x} {y}) scale({s})">')
    ring(24, 58, 58, 34, 74, 13, "mane2", "a")
    ring(20, 46, 50, 32, 60, 13, "mane", "b")
    ring(14, 34, 40, 26, 40, 12, "mane3", "a")
    c.add(f'<g {edge}><path d="M-50-34Q-64-62-40-66Q-22-64-24-46ZM50-34Q64-62 40-66Q22-64 24-46Z" fill="#d99a45"/>',
          '<path d="M0-62Q36-62 47-28Q50 2 34 22Q32 52 0 60Q-32 52-34 22Q-50 2-47-28Q-36-62 0-62Z" fill="url(#face)"/>',
          '<path d="M-10-28Q-13 0-17 14Q-8 26 0 26Q8 26 17 14Q13 0 10-28Q0-38-10-28Z" fill="#ffefc2" stroke="none" opacity=".75"/>',
          '<path d="M-30 30Q-30 14-14 16Q0 20 14 16Q30 14 30 30Q24 48 0 50Q-24 48-30 30Z" fill="#fff0cc"/>',
          '<path d="M-15 8Q0 2 15 8Q13 20 0 24Q-13 20-15 8Z" fill="#5a1a1c"/></g>',
          '<path d="M0 24V34M0 34Q-9 43-19 37M0 34Q9 43 19 37M-40-26Q-28-34-15-24M40-26Q28-34 15-24" fill="none" stroke="#4a1f0e" stroke-width="3.5" stroke-linecap="round"/>',
          '<path d="M-37-15Q-26-25-15-11Q-27-5-37-15ZM37-15Q26-25 15-11Q27-5 37-15Z" fill="#2a0f0a"/>')
    c.glow(-25, -14, 17, .75, "#ffc24a", 4)
    c.glow(25, -14, 17, .75, "#ffc24a", 4)
    c.add('<circle cx="-25" cy="-15" r="5" fill="#ffd25e"/><circle cx="25" cy="-15" r="5" fill="#ffd25e"/><circle cx="-25" cy="-15" r="2" fill="#1a0806"/><circle cx="25" cy="-15" r="2" fill="#1a0806"/>',
          '<path d="M-34 30h-16M-33 36l-15 5M34 30h16M33 36l15 5" stroke="#5a2a12" stroke-width="1.6" stroke-linecap="round" opacity=".7"/></g>')


def house():
    c = Canvas(1000, 470, "House card: Gryffindor", seed=5)
    ground(c, "#6e1422", "#1d060b")
    c.glow(205, 235, 300, .5, EMBER, 7)
    c.stars(50, 30, 30, 970, 440, 8)
    outer = "M80 74Q205 104 330 74V240Q326 356 205 412Q84 356 80 240Z"
    inner = "M97 95Q205 120 313 95V240Q309 343 205 393Q101 343 97 240Z"
    c.gradient("rim", (0, "#fff0bf", 1), (.35, "#cf9b3f", 1), (.7, "#7a4c16", 1), (1, "#e6bb62", 1))
    c.gradient("field", (0, "#b3212f", 1), (1, "#4d0b15", 1))
    c.gradient("sheen", (0, "#fff", 0), (.5, "#ffe9b0", .32), (1, "#fff", 0), vertical=False)
    c.defs.append(f'<clipPath id="shield"><path d="{outer}"/></clipPath>')
    c.css.append(".hang{animation:hang 9s ease-in-out infinite}@keyframes hang{50%{transform:translateY(-6px)}}"
                 ".sheen{animation:sheen 9s ease-in-out infinite}@keyframes sheen{0%,50%{transform:translateX(0)}80%,100%{transform:translateX(520px)}}")
    c.add('<ellipse cx="205" cy="432" rx="96" ry="9" fill="#000" opacity=".45"/>', '<g class="hang">',
          f'<path d="{outer}" fill="#000" opacity=".4" transform="translate(8 12)"/><path d="{outer}" fill="#5a3610" transform="translate(3 5)"/>',
          f'<path d="{outer}" fill="url(#rim)"/><path d="{inner}" fill="url(#field)" stroke="#3d0a12" stroke-width="2.5"/>',
          # The left half catches the light and the right half falls into shade.
          '<path d="M205 107V393Q309 343 313 240V95Q258 107 205 107Z" fill="#000" opacity=".2"/>',
          '<path d="M97 95Q150 107 205 107" fill="none" stroke="#ff9a8a" stroke-width="2" opacity=".5"/>')
    lion(c, 205, 214, .93)
    c.add('<g clip-path="url(#shield)"><g transform="skewX(-18)"><rect class="sheen" x="20" y="60" width="90" height="370" fill="url(#sheen)"/></g></g>', "</g>")
    c.text(660, 104, "HOUSE", "caps", 26, GILT, track=260)
    c.raised(660, 176, "Gryffindor", size=76, depth=6, glint=9)
    c.rule(660, 214, 250)
    c.text(660, 262, "Asks the hard question. Then dares to build the answer.", "ital", 27.5, CREAM)
    for i, trait in enumerate(("Courage", "Daring", "Resolve", "Curiosity")):
        x, y = 440 + (i % 2) * 262, 334 + (i // 2) * 62
        c.glow(x, y - 11, 30, .4, EMBER, 4)
        c.spark(x, y - 11, 14, GOLD)
        c.text(x + 28, y, trait, "caps", 32, CREAM, "start")
    c.embers(14, 60, 300, 940, 440, 170)
    # A small winged golden ball that never stays put.
    c.css.append(".seek{animation:seek 15s ease-in-out infinite}@keyframes seek{0%,100%{transform:translate(0,-6px)}12%{transform:translate(-90px,-30px)}30%{transform:translate(-330px,-26px)}42%{transform:translate(-545px,-14px)}54%{transform:translate(-562px,170px)}66%{transform:translate(-500px,346px)}82%{transform:translate(-160px,350px)}92%{transform:translate(24px,290px)}}"
                 ".wing{transform-origin:0 0;animation:wing .32s ease-in-out infinite alternate}@keyframes wing{to{transform:scaleY(.35)}}")
    c.gradient("ball", (0, "#fff6cf", 1), (.5, "#e2b04a", 1), (1, "#7d4d12", 1), radial=True)
    c.add('<g transform="translate(910 76)"><g class="seek">')
    c.glow(0, 0, 26, .5, "#ffcf6a", 3)
    c.add('<g fill="#fff3d0" opacity=".9"><g transform="translate(-6 -2)"><path class="wing" d="M0 0Q-12-14-30-13Q-20-7-24-4Q-12-1 0 3Z"/></g><g transform="translate(6 -2)"><path class="wing" d="M0 0Q12-14 30-13Q20-7 24-4Q12-1 0 3Z"/></g></g><circle r="7.5" fill="url(#ball)"/></g></g>')
    c.frame()
    c.save("house-gryffindor.svg")


def grimoire(c):
    c.gradient("leaf", (0, "#c4a96f", 1), (.25, "#f0dfb4", 1), (.49, "#a98c55", 1), (.51, "#8f7443", 1), (.72, "#efdcae", 1), (1, "#bfa268", 1), vertical=False)
    c.glow(0, -36, 80, .55, EMBER, 4)
    c.add(f'<g stroke="{INK}" stroke-width="3" stroke-linejoin="round"><path d="M0 62Q-46 32-92 52V40H92V52Q46 32 0 62Z" fill="#6e1c28"/><path d="M0 57Q-46 27-90 47V-28H90V47Q46 27 0 57Z" fill="#b59a66"/><path d="M0 52Q-46 22-88 42V-34Q-46-54 0-24Q46-54 88-34V42Q46 22 0 52Z" fill="url(#leaf)"/><path d="M0-24V52"/></g>',
          f'<path d="M-72-20q30-10 56 4M-72-2q30-10 56 4M-72 16q30-10 56 4M72-20q-30-10-56 4M72-2q-30-10-56 4M72 16q-30-10-56 4" stroke="{INK}" stroke-width="2.5" fill="none" opacity=".6"/>')
    for x, y, r in ((0, -62, 17), (-36, -72, 9), (38, -76, 11), (14, -92, 6)):
        c.spark(x, y, r, GILT, 'class="tw"')


def paw(c):
    c.gradient("pad", (0, "#fff0c9", 1), (.6, "#dcc899", 1), (1, "#a9865a", 1))
    c.glow(0, 8, 96, .4, EMBER, 5)
    c.add('<g fill="#5a2a1c" transform="translate(2 6)"><path d="M0 0C24 0 46 24 42 46C38 64 18 54 0 54S-38 64-42 46C-46 24-24 0 0 0Z"/><ellipse cx="-47" cy="-2" rx="14" ry="20" transform="rotate(-24 -47 -2)"/><ellipse cx="47" cy="-2" rx="14" ry="20" transform="rotate(24 47 -2)"/><ellipse cx="-18" cy="-32" rx="14.5" ry="22"/><ellipse cx="18" cy="-32" rx="14.5" ry="22"/></g>',
          f'<g fill="url(#pad)"><path d="M0 0C24 0 46 24 42 46C38 64 18 54 0 54S-38 64-42 46C-46 24-24 0 0 0Z"/><ellipse cx="-47" cy="-2" rx="14" ry="20" transform="rotate(-24 -47 -2)"/><ellipse cx="47" cy="-2" rx="14" ry="20" transform="rotate(24 47 -2)"/><ellipse cx="-18" cy="-32" rx="14.5" ry="22"/><ellipse cx="18" cy="-32" rx="14.5" ry="22"/></g>',
          f'<path d="M0 16v28M-14 30h28" stroke="{BURGUNDY}" stroke-width="8" stroke-linecap="round"/>')
    for a in range(0, 360, 45):
        c.spark(round(88 * math.cos(math.radians(a + 22))), round(88 * math.sin(math.radians(a + 22))), 8, GILT, 'class="tw"')


def ticket(c):
    c.gradient("card", (0, "#f3e2b4", 1), (.6, "#dcc899", 1), (1, "#b3915a", 1))
    c.css.append(".puff{opacity:0;animation:puff 7s ease-out infinite}@keyframes puff{0%{opacity:0;transform:translate(0,0)}20%{opacity:.5}100%{opacity:0;transform:translate(34px,-46px)}}")
    for i in range(4):
        c.add(f'<g class="puff" style="animation-delay:-{i * 1.75}s"><circle cx="{-44 + i * 9}" cy="-58" r="{11 + i * 2}" fill="#d9c7b4" opacity=".45"/></g>')
    c.add(f'<g transform="rotate(-9)"><path d="M-96-50H96V-14A14 14 0 0 0 96 14V50H-96V14A14 14 0 0 0-96-14Z" fill="#6b4a22" transform="translate(3 6)"/><path d="M-96-50H96V-14A14 14 0 0 0 96 14V50H-96V14A14 14 0 0 0-96-14Z" fill="url(#card)" stroke="{INK}" stroke-width="3"/>'
          f'<path d="M34-46V46" stroke="{INK}" stroke-width="2.5" stroke-dasharray="6 6"/>')
    c.text(-30, 6, "9¾", "caps", 58, BURGUNDY)
    c.text(-30, 34, "ONE WAY", "caps", 17, INK, track=80)
    pattern = ("11101", "10110", "11011", "01101", "10111")
    c.add(f'<path d="' + "".join(f"M{44 + x * 9} {-22 + y * 9}h8v8h-8z" for y, r in enumerate(pattern) for x, v in enumerate(r) if v == "1") + f'" fill="{INK}"/></g>')


def artifacts():
    cards = [("research-companion", "The Restricted Section Grimoire", ("Research", "Companion Pro"), grimoire, ("#3b1219", "#0f0608")),
             ("vetmind", "The Magical Creatures Compendium", ("VetMind AI",), paw, ("#7a1f2d", "#22090f")),
             ("railyatri", "The Enchanted Platform Ticket", ("Railyatri", "Reservation System"), ticket, ("#3a2a14", "#140e07"))]
    for i, (name, artifact, lines, icon, shades) in enumerate(cards):
        c = Canvas(1000, 270, f"{' '.join(lines)}: {artifact}", seed=40 + i)
        ground(c, *shades)
        c.stars(34, 30, 24, 970, 246, 5)
        c.glow(165, 135, 170, .4, EMBER, 6)
        # Each artifact hovers above its own shadow, ringed by circling lights.
        c.css.append(".lev{animation:lev 7s ease-in-out infinite}@keyframes lev{50%{transform:translateY(-9px)}}"
                     ".shade{transform-box:fill-box;transform-origin:center;animation:shade 7s ease-in-out infinite}@keyframes shade{50%{transform:scale(.84)}}")
        c.add('<g transform="translate(165 137)"><ellipse class="shade" cy="95" rx="70" ry="8" fill="#000" opacity=".5"/>')
        c.orbit(116, 26, False, 34, 40)
        c.add('<g class="lev"><g transform="scale(.92)">')
        icon(c)
        c.add("</g></g>")
        c.orbit(116, 26, True, 34, 40)
        c.add("</g>")
        c.text(312, 78, artifact, "ital", 36, GILT, "start")
        size = 62 if len(lines) == 1 else 49
        for j, line in enumerate(lines):
            c.raised(312, (158 if len(lines) == 1 else 142) + j * 62, line, size=size, anchor="start", depth=5, glint=10, delay=i + j * .25)
        if len(lines) == 1:
            c.add(f'<path d="M312 192H900" stroke="{GOLD}" stroke-width="2"/>')
            c.spark(916, 192, 13)
        c.embers(8, 300, 120, 960, 250, 110)
        c.frame(12, corner=36)
        c.save(f"artifact-{name}.svg")


def quests():
    c = Canvas(1000, 590, "Quest board with four open quests", seed=9)
    c.add(f'<rect width="1000" height="590" rx="14" fill="#20140b"/>')
    for i in range(6):
        y = 14 + i * 94
        c.add(f'<rect x="14" y="{y}" width="972" height="90" fill="{("#3b2716", "#34210f", "#402b19")[i % 3]}"/>')
        for _ in range(3):
            gy = y + c.rng.uniform(12, 78)
            c.add(f'<path d="M14 {gy:.0f}Q{c.rng.uniform(200, 800):.0f} {gy + c.rng.uniform(-14, 14):.0f} 986 {gy + c.rng.uniform(-6, 6):.0f}" fill="none" stroke="#1b1008" stroke-width="1.5" opacity=".55"/>')
    c.gradient("board", (.4, "#000", 0), (1, "#000", .62), radial=True)
    c.gradient("note", (0, "#f0dfb2", 1), (.6, "#dcc899", 1), (1, "#b8965c", 1))
    c.glow(500, 300, 470, .34, EMBER, 6, .7)
    c.add('<rect width="1000" height="590" rx="14" fill="url(#board)"/>')
    c.css.append(".sway{transform-origin:0 -94px;animation:sway 8s ease-in-out infinite}@keyframes sway{0%,100%{transform:rotate(-1.1deg)}50%{transform:rotate(1.1deg)}}")
    c.frame(14, corner=40)
    notes = [("Explore", ("Agentic AI",), -2.2), ("Build", ("intelligent AI", "applications"), 1.6),
             ("Study", ("advanced ML", "and LLM systems"), 1.8), ("Sharpen", ("software engineering", "and DSA skills"), -1.5)]
    for i, (verb, lines, tilt) in enumerate(notes):
        x, y = 278 + (i % 2) * 444, 168 + (i // 2) * 254
        c.add(f'<g transform="translate({x} {y}) rotate({tilt})"><g class="sway" style="animation-delay:-{i * 2.3:.1f}s;animation-duration:{7 + i}s"><path d="M-192-96h400v216h-400z" fill="#000" opacity=".22"/><path d="M-196-98h400v212h-400z" fill="#000" opacity=".35"/>',
              f'<path d="M-200-106L-120-102L-20-107L90-103L200-106L197 0L201 106L80 102L-40 107L-200 104L-197 10Z" fill="url(#note)"/><path d="M150 105L201 106L199 62Q188 92 150 105Z" fill="#9c7a45" opacity=".55"/>',
              f'<path d="M-186-92H186V92H-186Z" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".5"/>')
        c.raised(0, -24, verb, size=46, depth=2, side="#c9a868", face="ink", glint=0)
        for j, line in enumerate(lines):
            c.text(0, (38 if len(lines) == 1 else 26) + j * 40, line, "body", 38, INK)
        c.add(f'<circle cx="3" cy="-89" r="14" fill="#000" opacity=".4"/><circle cy="-94" r="14" fill="{CRIMSON}"/><circle cx="-4" cy="-98" r="4" fill="#e08a90"/></g></g>')
    c.candle(500, 100, 34, 1, 7)
    c.candle(500, 330, 42, 1.25, 6)
    c.embers(12, 60, 330, 940, 570, 200)
    c.save("quest-board.svg")


def owl_post():
    c = Canvas(1000, 440, "An owl delivering a sealed letter", seed=14)
    ground(c, "#0d070b", "#4a1720")
    c.gradient("note", (0, "#f0dfb2", 1), (.6, "#dcc899", 1), (1, "#b8965c", 1))
    c.gradient("body", (0, "#5e3a18", 1), (.35, "#b98a52", 1), (.7, "#94672f", 1), (1, "#4a2c10", 1), vertical=False)
    c.gradient("breast", (0, "#fff0c8", 1), (1, "#c9a56a", 1))
    c.glow(178, 220, 230, .4, EMBER, 7)
    c.css.append(".lev{animation:lev 8s ease-in-out infinite}@keyframes lev{50%{transform:translateY(-7px)}}"
                 ".owl{transform-origin:178px 366px;animation:owl 5s ease-in-out infinite}@keyframes owl{50%{transform:scale(1.012,1.018)}}"
                 ".head{transform-origin:178px 200px;animation:head 11s ease-in-out infinite}@keyframes head{0%,55%,100%{transform:rotate(0)}65%,82%{transform:rotate(-9deg)}}"
                 ".seal{animation:seal 5s ease-in-out infinite}@keyframes seal{50%{opacity:.35}}")
    c.stars(70, 24, 24, 976, 300, 12)
    # Letter
    c.add(f'<g class="lev"><g transform="rotate(-2 640 230)"><path d="M352 84H930V384H352Z" fill="#000" opacity=".4" transform="translate(7 9)"/>'
          f'<path d="M352 84H930V384H352Z" fill="#8f6f3d" transform="translate(2 4)"/><path d="M352 84H930V384H352Z" fill="url(#note)"/><path d="M352 84L640 270L930 84" fill="none" stroke="#8f6f3d" stroke-width="2" opacity=".28"/><path d="M366 98H916V370H366Z" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".55"/>')
    c.raised(640, 156, "To the Curious Reader,", size=35, depth=2, side="#c9a868", face="ink", glint=0)
    for i, line in enumerate(("The desk beside the window,", "surrounded by unfinished ideas,", "wherever this owl finds you.")):
        c.text(640, 212 + i * 44, line, "ital", 37, INK)
    c.gradient("seal", (0, "#c23a4a", 1), (.7, "#8a1f30", 1), (1, "#571019", 1), radial=True)
    c.add('<g class="seal">')
    c.glow(856, 336, 78, .55, "#ff7a4a")
    c.add("</g>")
    c.add(f'<circle cx="858" cy="341" r="39" fill="#3d0b13"/><circle cx="856" cy="336" r="39" fill="url(#seal)"/><circle cx="856" cy="336" r="29" fill="none" stroke="#4a101b" stroke-width="3"/>')
    c.text(856, 352, "G", "deco", 44, "#f3cdb8")
    c.add("</g></g>")
    # Owl on a branch
    c.add('<path d="M20 372Q180 352 330 376" fill="none" stroke="#1a0d08" stroke-width="18" stroke-linecap="round"/><path d="M20 367Q180 347 330 371" fill="none" stroke="#6b4022" stroke-width="4" stroke-linecap="round" opacity=".7"/><g class="owl">',
          '<g stroke="#4a3118" stroke-width="3" stroke-linejoin="round"><path d="M150 330L132 412L186 414L222 412L206 330Z" fill="#8a6236"/>'
          '<path d="M178 122Q262 118 262 236Q260 344 178 362Q96 344 94 236Q94 118 178 122Z" fill="url(#body)"/>'
          '<path d="M178 214Q226 214 222 270Q214 336 178 352Q142 336 134 270Q130 214 178 214Z" fill="url(#breast)"/>'
          '<path d="M98 212Q74 290 122 344Q140 280 126 218ZM258 212Q282 290 234 344Q216 280 230 218Z" fill="#7d5429"/>'
          '</g>',
          '<g fill="none" stroke="#8a6236" stroke-width="3"><path d="M156 246q7 10 14 0q8 10 16 0q7 10 14 0M152 272q8 10 17 0q9 10 18 0q8 10 17 0M160 298q9 10 18 0q9 10 18 0"/></g>',
          '<g class="head"><g stroke="#4a3118" stroke-width="3" stroke-linejoin="round"><path d="M100 170Q100 130 178 122Q256 130 256 170Q250 216 178 220Q106 216 100 170Z" fill="url(#body)"/><path d="M108 156Q98 118 112 98Q134 122 178 126Q222 122 244 98Q258 118 248 156Z" fill="#8a6236"/>'
          '<circle cx="144" cy="172" r="38" fill="#ead7ab"/><circle cx="212" cy="172" r="38" fill="#ead7ab"/></g>',
          '<g class="bl"><circle cx="146" cy="172" r="23" fill="#f0a830"/><circle cx="210" cy="172" r="23" fill="#f0a830"/><circle cx="149" cy="172" r="13" fill="#120c06"/><circle cx="207" cy="172" r="13" fill="#120c06"/><circle cx="154" cy="166" r="4" fill="#fff"/><circle cx="212" cy="166" r="4" fill="#fff"/></g>',
          '<path d="M178 180L191 196L178 220L165 196Z" fill="#d08a2c" stroke="#4a3118" stroke-width="2.5"/></g></g>',
          '<path d="M150 356v18M160 358v18M170 358v18M188 358v18M198 358v18M208 356v18" stroke="#d08a2c" stroke-width="7" stroke-linecap="round"/>')
    c.css.append(".fall{opacity:0;animation:fall 14s ease-in-out infinite}@keyframes fall{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:.8}35%{transform:translate(46px,110px) rotate(70deg)}60%{opacity:.7;transform:translate(-14px,220px) rotate(-20deg)}85%,100%{opacity:0;transform:translate(36px,330px) rotate(60deg)}}")
    for x, delay in ((276, 0), (62, 6)):
        c.add(f'<g transform="translate({x} 60)"><g class="fall" style="animation-delay:-{delay}s"><path d="M0 0Q12 10 6 34Q-8 20 0 0Z" fill="#d8b987"/><path d="M1 4L5 32" stroke="#8a6236" stroke-width="1.2"/></g></g>')
    c.embers(9, 40, 260, 340, 420, 170)
    c.candle(300, 96, 30, .9, 7)
    c.css.append(".bl{animation:bl 6s infinite;transform-origin:178px 172px}@keyframes bl{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.06)}}")
    c.frame(12, corner=36)
    c.save("owl-post.svg")


def closing():
    c = Canvas(1000, 210, "Mischief Managed", seed=17)
    ground(c, "#e2cf9f", "#b48f55")
    # Folds: each panel of parchment catches the light differently.
    c.gradient("fold", (0, "#000", .2), (.12, "#fff", .14), (.6, "#fff", 0), (1, "#3a1a08", .2), vertical=False)
    c.add("".join(f'<rect x="{x}" width="250" height="210" fill="url(#fold)"/>' for x in (0, 250, 500, 750)))
    c.glow(120, 60, 300, .4, "#ffce7a", 5, .7)
    c.glow(880, 60, 300, .4, "#ffce7a", 6, .7)
    c.add(f'<path d="M250 0V210M500 0V210M750 0V210" stroke="#8a6a3a" stroke-width="2" opacity=".3"/>',
          f'<rect x="14" y="14" width="972" height="182" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".6"/>')
    c.raised(500, 112, "Mischief Managed.", size=74, depth=4, side="#c4a062", face="ink", glint=12)
    trail(c, [(90 + i * 39, 162 + 7 * math.sin(i / 1.9)) for i in range(22)], seconds=10)
    c.embers(8, 60, 110, 940, 200, 110, "#8a4a1a")
    c.save("mischief-managed.svg")


if __name__ == "__main__":
    for draw in (entrance, plates, house, artifacts, quests, owl_post, closing):
        draw()
