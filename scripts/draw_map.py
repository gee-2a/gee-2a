"""Draw assets/marauders-map.webp from live GitHub data.

Needs GITHUB_TOKEN and PROFILE_LOGIN, which the workflow provides.
Pass a JSON file instead to draw from saved data: python scripts/draw_map.py data.json

The parchment is a photographed 3D scene, stored as three layers of light in
scripts/map. The ink goes on before the light, so the writing darkens with the
paper and follows the flicker of the candles.
"""
import json
import math
import os
import random
import sys
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "marauders-map.webp"
STATE = HERE / "map" / "last-drawn.json"
WIDTH, HEIGHT = 1000, 1060
FRAMES, FPS = 36, 10
SCALE = 2  # the ink is drawn at twice the size, then reduced
REDRAW_AFTER_DAYS = 7

INK = (46, 22, 12)
BURGUNDY = (118, 10, 22)
FONTS = {"title": "CinzelDecorative-Bold.ttf", "body": "IMFeENrm28P.ttf", "italic": "IMFeENit28P.ttf"}

QUERY = """query($login:String!){user(login:$login){
  repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){
    totalCount nodes{primaryLanguage{name}}}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "marauders-map"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        reply = json.load(response)
    if reply.get("errors"):
        sys.exit(f"GitHub returned an error: {reply['errors']}")
    user = reply["data"]["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    repos = user["repositories"]
    return {
        "login": login,
        "repos": repos["totalCount"],
        "languages": Counter(n["primaryLanguage"]["name"] for n in repos["nodes"] if n["primaryLanguage"]),
        "total": calendar["totalContributions"],
        "days": [[d["date"], d["contributionCount"]] for w in calendar["weeks"] for d in w["contributionDays"]],
    }


def streaks(days):
    longest = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        longest = max(longest, run)
    # Today does not break a streak until it is over.
    past = days[:-1] if days and not days[-1][1] else days
    current = 0
    for _, count in reversed(past):
        if not count:
            break
        current += 1
    return current, longest


def summary(data):
    """The numbers written on the map. While they stay the same there is nothing new to commit."""
    return {
        "login": data["login"], "repos": data["repos"], "total": data["total"],
        "streaks": list(streaks(data["days"])), "languages": sorted(data["languages"].items()),
    }


def is_fresh(data):
    if not (OUT.exists() and STATE.exists()):
        return False
    last = json.loads(STATE.read_text(encoding="utf-8"))
    age = date.fromisoformat(data["days"][-1][0]) - date.fromisoformat(last["date"])
    return last["summary"] == json.loads(json.dumps(summary(data))) and age.days < REDRAW_AFTER_DAYS


def plural(n, word):
    return word if n == 1 else word + "s"


class Ink:
    """A sheet of ink: each stroke has a colour and a strength."""

    def __init__(self):
        size = (WIDTH * SCALE, HEIGHT * SCALE)
        self.layers = {INK: Image.new("L", size), BURGUNDY: Image.new("L", size)}
        self.pens = {colour: ImageDraw.Draw(layer) for colour, layer in self.layers.items()}
        self.fonts = {}
        self.rng = random.Random(3)

    def font(self, name, size):
        key = name, size
        if key not in self.fonts:
            self.fonts[key] = ImageFont.truetype(str(HERE / "fonts" / FONTS[name]), size * SCALE)
        return self.fonts[key]

    def width(self, text, name, size):
        return self.font(name, size).getlength(text) / SCALE

    def text(self, x, y, text, name, size, colour=INK, anchor="ms", strength=.92):
        self.pens[colour].text((x * SCALE, y * SCALE), text, int(255 * strength), self.font(name, size), anchor=anchor)

    def line(self, points, width=1.5, colour=INK, strength=.8, wobble=.5):
        """A pen line that is never quite straight."""
        path = []
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            steps = max(1, int(math.hypot(x1 - x0, y1 - y0) / 14))
            for i in range(steps):
                t = i / steps
                path.append((x0 + (x1 - x0) * t + self.rng.uniform(-wobble, wobble), y0 + (y1 - y0) * t + self.rng.uniform(-wobble, wobble)))
        path.append(points[-1])
        self.pens[colour].line([(x * SCALE, y * SCALE) for x, y in path], fill=int(255 * strength), width=round(width * SCALE), joint="curve")

    def box(self, x, y, w, h, fill, colour=INK):
        self.pens[colour].rounded_rectangle([x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE], radius=2 * SCALE, fill=int(255 * fill))

    def coverage(self):
        """Reduce to one coverage map per colour, with ink that soaked in unevenly."""
        grain = np.random.default_rng(4).random((HEIGHT // 3 + 1, WIDTH // 3 + 1)) * 255
        grain = Image.fromarray(grain.astype("uint8")).resize((WIDTH, HEIGHT), Image.BICUBIC)
        grain = .84 + .16 * np.asarray(grain, np.float32) / 255
        return {c: np.asarray(layer.resize((WIDTH, HEIGHT), Image.LANCZOS), np.float32) / 255 * grain for c, layer in self.layers.items()}


def rule(ink, x, y, half):
    ink.line([(x - half, y), (x - 16, y)], 1.6)
    ink.line([(x + 16, y), (x + half, y)], 1.6)
    ink.pens[BURGUNDY].polygon([(q * SCALE, r * SCALE) for q, r in ((x - 9, y), (x, y - 9), (x + 9, y), (x, y + 9))], fill=230)


def compass(ink, x, y, r):
    for i in range(16):
        angle = math.tau * i / 16
        length = r if i % 4 == 0 else r * .66 if i % 2 == 0 else r * .4
        tip = (x + length * math.sin(angle), y - length * math.cos(angle))
        for side in (-1, 1):
            base = (x + r * .15 * math.sin(angle + side * .75), y - r * .15 * math.cos(angle + side * .75))
            shape = [(q * SCALE, w * SCALE) for q, w in ((x, y), base, tip)]
            ink.pens[INK].polygon(shape, fill=215 if side > 0 else 45, outline=215)
    for q in (.78, .86):
        ink.pens[INK].ellipse([(x - r * q) * SCALE, (y - r * q) * SCALE, (x + r * q) * SCALE, (y + r * q) * SCALE], outline=150, width=SCALE)


def chamber(ink, x, y, w, h):
    """A room on the plan: thick walls, a doorway below and a stair beside it."""
    door = 44
    left, right, middle = x, x + w, x + w / 2
    for inset, width in ((0, 3.6), (8, 1.3)):
        ink.line([(middle - door / 2, y + h - inset), (left + inset, y + h - inset), (left + inset, y + inset),
                  (right - inset, y + inset), (right - inset, y + h - inset), (middle + door / 2, y + h - inset)], width, strength=.88)
    for side in (-1, 1):
        ink.line([(middle + side * door / 2, y + h), (middle + side * door / 2, y + h - 8)], 2)
        for corner in (y, y + h):
            cx = middle + side * w / 2
            ink.box(cx - 7, corner - 7, 14, 14, .9)


def footprint(size=44):
    """One left shoe, pointing up."""
    k = 6
    image = Image.new("L", (size * k, size * k))
    pen = ImageDraw.Draw(image)
    pen.ellipse([.36 * size * k, .10 * size * k, .66 * size * k, .60 * size * k], fill=255)
    pen.ellipse([.41 * size * k, .66 * size * k, .63 * size * k, .92 * size * k], fill=255)
    return image.filter(ImageFilter.GaussianBlur(k * .7))


def stamp(target, shoe, x, y, angle, mirror, strength, size=30):
    if strength <= 0:
        return
    image = shoe.transpose(Image.FLIP_LEFT_RIGHT) if mirror else shoe
    image = image.rotate(-math.degrees(angle), Image.BICUBIC).resize((size, size), Image.LANCZOS)
    x0, y0 = round(x - size / 2), round(y - size / 2)
    part = target[y0:y0 + size, x0:x0 + size]
    np.maximum(part, np.asarray(image, np.float32) / 255 * strength, out=part)


def write_map(data):
    """Everything that stays still. Returns the ink and the places where steps are recent."""
    days = data["days"]
    current, longest = streaks(days)
    ink = Ink()

    # Border and title
    for inset, width in ((44, 2.2), (52, 1)):
        ink.line([(inset, inset), (WIDTH - inset, inset), (WIDTH - inset, HEIGHT - inset), (inset, HEIGHT - inset), (inset, inset)], width, strength=.75)
    ink.text(500, 122, "The Marauder’s Map", "title", 66, BURGUNDY, strength=.95)
    ink.text(500, 168, f"revealing every step of {data['login']}", "italic", 36)
    rule(ink, 500, 194, 300)

    # Contribution corridor: one square, one day
    ink.text(72, 246, "The Commit Corridors", "title", 27, anchor="ls")
    ink.text(928, 246, "one square, one day", "italic", 28, anchor="rs")
    first = date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    peak = max(1, max(n for _, n in days))
    left, top, step = 72, 292, 856 / 53
    recent_days = [iso for iso, count in days if count][-12:]
    seen, last_x, recent = None, -100, []
    for i, (iso, count) in enumerate(days):
        week, row = divmod(i + offset, 7)
        x, y = left + week * step, top + row * step
        day = date.fromisoformat(iso)
        if day.month != seen:
            if x - last_x > 50 and x < 900:
                ink.text(x, 283, day.strftime("%b"), "body", 25, anchor="ls")
                last_x = x
            seen = day.month
        if count:
            ink.box(x + .5, y + .5, 13.5, 13.5, .62 + .36 * math.sqrt(count / peak), BURGUNDY)
            if iso in recent_days:
                recent.append((x + 7, y + 7))
        else:
            ink.pens[INK].rounded_rectangle([(x + 1) * SCALE, (y + 1) * SCALE, (x + 13.5) * SCALE, (y + 13.5) * SCALE], radius=2 * SCALE, outline=105, width=SCALE)

    # Four chambers
    rooms = [
        (data["total"], plural(data["total"], "contribution"), "past year"),
        (current, plural(current, "day"), "current streak"),
        (longest, plural(longest, "day"), "longest streak"),
        (data["repos"], "repository" if data["repos"] == 1 else "repositories", "public, original"),
    ]
    for i, (number, unit, label) in enumerate(rooms):
        x = 72 + i * 219
        chamber(ink, x, 446, 199, 180)
        ink.text(x + 99.5, 526, f"{number:,}", "title", 60 if number < 10000 else 46, BURGUNDY, strength=.95)
        ink.text(x + 99.5, 562, unit, "body", 31)
        ink.text(x + 99.5, 596, label, "italic", 28)
        if i < 3:  # a short stair joins this chamber to the next
            for k in range(6):
                ink.line([(x + 202 + k * 3, 520), (x + 202 + k * 3, 552)], 1, strength=.6, wobble=.2)

    # Languages, shelved as books
    ink.text(72, 790, "The Library of Tongues", "title", 27, anchor="ls")
    ink.text(928, 790, "repositories by main language", "italic", 28, anchor="rs")
    languages = Counter(data["languages"]).most_common(5)
    most = languages[0][1] if languages else 1
    for i, (name, count) in enumerate(languages):
        y = 834 + i * 36
        name = "".join(c for c in name if 32 <= ord(c) < 127)
        size = 31 if ink.width(name, "body", 31) < 240 else 24
        ink.text(312, y, name, "body", size, anchor="rs")
        length = 394 * count / most
        ink.box(330, y - 20, length, 21, .95 - i * .05, BURGUNDY)
        for q in (8, 14, length - 14, length - 8):
            if length > 34:
                ink.line([(330 + q, y - 19), (330 + q, y)], 1.2, strength=.55, wobble=.1)
        ink.text(346 + length, y, str(count), "title", 25, anchor="ls")
    compass(ink, 862, 892, 66)
    drawn = date.fromisoformat(days[-1][0])
    ink.text(928, 992, f"last drawn {drawn.day} {drawn:%B %Y}", "italic", 25, anchor="rs")
    return ink, recent


def flicker(t, seed, amount):
    rng = random.Random(seed)
    return 1 + amount * sum(math.sin(math.tau * (f * t + rng.random())) / f ** .5 for f in (1, 2, 3, 5))


def light_layer(name):
    """Stored layers are display-encoded and halved, so bright spots survive as 8-bit colour."""
    return (np.asarray(Image.open(HERE / "map" / f"{name}.jpg").convert("RGB"), np.float32) / 255) ** 2.2 * 2


def tone(x):
    x = x * 1.35
    x = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
    return x ** (1 / 2.2)


def draw(data):
    key, candle0, candle1 = (light_layer(n) for n in ("daylight", "candle-0", "candle-1"))
    ink, recent = write_map(data)
    pigment = np.ones((HEIGHT, WIDTH, 3), np.float32)
    for colour, cover in ink.coverage().items():
        shade = (np.float32(colour) / 255) ** 2.2 * 1.1
        pigment *= 1 - cover[..., None] * (1 - shade)

    # The newest steps glow like embers.
    ys, xs = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    embers = np.zeros((HEIGHT, WIDTH), np.float32)
    for x, y in recent:
        embers += np.exp(-((xs - x) ** 2 + (ys - y) ** 2) / 130)

    # Footsteps cross the corridor between the chambers and the library.
    shoe = footprint()
    count = 26
    path = [(92 + i * 32.4, 706 + 13 * math.sin(i / 3.1)) for i in range(count)]
    name = data["login"]
    half = ink.width(name, "italic", 28) / 2 + 20
    frames = []
    dither = np.random.default_rng(1).random((HEIGHT, WIDTH, 1)) - .5
    for frame in range(FRAMES):
        t = frame / FRAMES
        walker = t * 1.32 * count  # the walker leaves the map before the loop starts again
        steps = np.zeros((HEIGHT, WIDTH), np.float32)
        for i, (x, y) in enumerate(path):
            age = walker - i
            if age > 0:
                strength = min(1, age * 1.5) * max(0, 1 - max(0, age - 3) / 7)
                angle = math.pi / 2 + .42 * math.cos(i / 3.1)
                stamp(steps, shoe, x, y + (8 if i % 2 else -8), angle, bool(i % 2), .92 * strength)
        light = key + candle0 * flicker(t, 1, .055) + candle1 * flicker(t, 2, .055)
        image = light * pigment * (1 - steps[..., None] * (1 - (np.float32(INK) / 255) ** 2.2))
        image += embers[..., None] * np.float32([.60, .07, .01]) * (.55 + .45 * math.sin(math.tau * t))
        image = np.clip(tone(image) * 255 + .5 + dither, 0, 255).astype("uint8")
        picture = Image.fromarray(image)

        # A name follows the newest step on a slip of paper.
        head = min(walker, count - 1)
        fade = min(1, walker / 1.5, max(0, (count + 4 - walker) / 3))
        if fade > 0:
            x = min(max(92 + head * 32.4, 62 + half), 938 - half)
            y = 644 + 6 * math.sin(head / 3.1)
            slip = picture.copy()
            pen = ImageDraw.Draw(slip)
            pen.polygon([(x - half, y), (x + half, y), (x + half - 8, y + 16), (x + half, y + 32), (x - half, y + 32), (x - half + 8, y + 16)], fill=(222, 184, 124), outline=INK)
            pen.text((x, y + 24), name, INK, ImageFont.truetype(str(HERE / "fonts" / FONTS["italic"]), 28), anchor="ms")
            picture = Image.blend(picture, slip, fade)
        frames.append(picture)

    OUT.parent.mkdir(exist_ok=True)
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, quality=62, method=4)
    STATE.write_text(json.dumps({"date": data["days"][-1][0], "summary": summary(data)}, indent=1) + "\n", encoding="utf-8")
    print(f"Drew {OUT.name}: {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as handle:
            draw(json.load(handle))
    else:
        live = fetch(os.environ["PROFILE_LOGIN"], os.environ["GITHUB_TOKEN"])
        if is_fresh(live):
            print("Nothing has moved since the last drawing.")
        else:
            draw(live)
