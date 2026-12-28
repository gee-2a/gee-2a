"""Draw assets/marauders-map.svg from live GitHub data.

Needs GITHUB_TOKEN and PROFILE_LOGIN, which the workflow provides.
Pass a JSON file instead to draw from saved data: python scripts/draw_map.py data.json
"""
import json
import math
import os
import sys
import urllib.request
from collections import Counter
from datetime import date

from ink import BURGUNDY, INK, Canvas, trail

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


def plural(n, word):
    return word if n == 1 else word + "s"


def draw(data):
    days = data["days"]
    current, longest = streaks(days)
    c = Canvas(1000, 1044, "The Marauder's Map: live GitHub activity", seed=3)
    rng = c.rng

    # Parchment with worn edges, stains and fold lines.
    c.gradient("paper", (0, "#e8d8ae", 1), (.7, "#d9c391", 1), (1, "#b8965c", 1), radial=True)
    c.gradient("stain", (0, "#8f6a35", .2), (.75, "#8f6a35", .13), (1, "#8f6a35", 0), radial=True)
    edge = [(x, 10 + rng.uniform(-5, 6)) for x in range(12, 989, 24)]
    edge += [(990 + rng.uniform(-6, 5), y) for y in range(12, 1033, 24)]
    edge += [(x, 1034 + rng.uniform(-6, 5)) for x in range(988, 11, -24)]
    edge += [(10 + rng.uniform(-5, 6), y) for y in range(1032, 11, -24)]
    shape = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in edge) + "Z"
    c.defs.append(f'<clipPath id="sheet"><path d="{shape}"/></clipPath>')
    c.gradient("fold", (0, "#2a1206", .2), (.1, "#fff6d8", .22), (.55, "#fff6d8", 0), (1, "#2a1206", .16), vertical=False)
    c.add(f'<path d="{shape}" fill="url(#paper)" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    for _ in range(9):
        c.add(f'<circle cx="{rng.uniform(80, 920):.0f}" cy="{rng.uniform(80, 930):.0f}" r="{rng.uniform(30, 95):.0f}" fill="url(#stain)"/>')
    c.add('<g clip-path="url(#sheet)">', "".join(f'<rect x="{x}" width="333.5" height="1044" fill="url(#fold)"/>' for x in (0, 333.3, 666.6)))
    # Candlelight falls across the corners of the table.
    c.glow(60, 60, 330, .5, "#ffc36a", 5)
    c.glow(940, 980, 360, .5, "#ffc36a", 6.5)
    c.add("</g>")
    c.add('<path d="M333 14V1030M667 14V1030M14 505H986" stroke="#8a6a3a" stroke-width="2" opacity=".22"/>',
          f'<rect x="32" y="32" width="936" height="980" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".6"/>')

    # Title
    c.raised(500, 112, "The Marauder’s Map", size=64, depth=3, side="#b8965c", face="ink", glint=0)
    c.text(500, 160, f"revealing every step of {data['login']}", "ital", 34, INK)
    c.rule(500, 192, 330, INK)

    # Contribution corridor
    c.text(50, 246, "The Commit Corridors", "caps", 28, INK, "start")
    c.text(950, 246, "one square, one day", "ital", 27, INK, "end")
    first = date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    peak = max(1, max(n for _, n in days))
    left, top, step = 50, 292, 900 / 53
    seen, last_x = None, -100
    recent = [iso for iso, count in days if count][-12:]  # the newest steps still glow
    for i, (iso, count) in enumerate(days):
        week, row = divmod(i + offset, 7)
        x, y = left + week * step, top + row * step
        day = date.fromisoformat(iso)
        if day.month != seen:
            if x - last_x > 50 and x < 920:
                c.text(x, 283, day.strftime("%b"), "body", 24, INK, "start")
                last_x = x
            seen = day.month
        if count:
            shade = .5 + .5 * math.sqrt(count / peak)
            if iso in recent:
                c.glow(round(x + 7), round(y + 7), 17, .55, "#e0442e", 4)
            c.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="14.5" height="14.5" rx="2" fill="{BURGUNDY}" opacity="{shade:.2f}"/>')
        else:
            c.add(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="13.5" height="13.5" rx="2" fill="{INK}" fill-opacity=".05" stroke="{INK}" stroke-width=".7" stroke-opacity=".35"/>')

    # Four chambers
    rooms = [
        (data["total"], plural(data["total"], "contribution"), "past year"),
        (current, plural(current, "day"), "current streak"),
        (longest, plural(longest, "day"), "longest streak"),
        (data["repos"], plural(data["repos"], "repository") if data["repos"] == 1 else "repositories", "public, original"),
    ]
    for i, (number, unit, label) in enumerate(rooms):
        x = 50 + i * 230
        c.add(f'<path d="M{x + 80} 470H{x}V650H{x + 210}V470H{x + 130}" fill="{INK}" fill-opacity=".05" stroke="{INK}" stroke-width="3"/>',
              f'<path d="M{x + 8} 478V642H{x + 202}V478" fill="none" stroke="{INK}" stroke-width="1" opacity=".6"/>')
        c.text(x + 105, 552, f"{number:,}", "caps", 66, BURGUNDY)
        c.text(x + 105, 592, unit, "body", 30, INK)
        c.text(x + 105, 626, label, "ital", 28, INK)

    # Footsteps between the chambers and the library, with a name that walks along.
    steps, seconds = 22, 12
    trail(c, [(70 + i * 41, 722 + 9 * math.sin(i / 2.1)) for i in range(steps)], seconds=seconds)
    name = data["login"]
    half = c.width(name, "ital", 26) / 2 + 20
    reach = 41 * (steps - 1) - 2 * half + 40
    c.css.append(f".walk{{animation:walk {seconds}s linear infinite}}@keyframes walk{{0%{{transform:translateX(0);opacity:0}}4%{{opacity:1}}50%{{transform:translateX({reach:.0f}px);opacity:1}}62%,100%{{transform:translateX({reach:.0f}px);opacity:0}}}}")
    c.add(f'<g class="walk"><path d="M{50} 664h{2 * half:.0f}l-9 17l9 17h-{2 * half:.0f}l9-17z" fill="#efdfb3" stroke="{INK}" stroke-width="1.8"/>')
    c.text(50 + half, 688, name, "ital", 26, INK)
    c.add("</g>")

    # Languages
    c.text(50, 790, "The Library of Tongues", "caps", 28, INK, "start")
    c.text(950, 790, "repositories by main language", "ital", 27, INK, "end")
    top_languages = Counter(data["languages"]).most_common(5)
    most = top_languages[0][1] if top_languages else 1
    for i, (name, count) in enumerate(top_languages):
        y = 834 + i * 36
        name = "".join(ch for ch in name if 32 <= ord(ch) < 127)
        c.text(290, y, name, "body", 30, INK, "end")
        width = 560 * count / most
        c.add(f'<rect x="310" y="{y - 20}" width="{width:.0f}" height="20" rx="3" fill="{BURGUNDY}" opacity="{.95 - i * .11:.2f}"/>')
        c.text(326 + width, y, str(count), "caps", 26, INK, "start")

    c.embers(12, 60, 520, 940, 1000, 260, "#a5381c")
    drawn = date.fromisoformat(days[-1][0])
    c.text(950, 1002, f"last drawn {drawn.day} {drawn:%B %Y}", "ital", 24, INK, "end")
    c.save("marauders-map.svg")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as handle:
            draw(json.load(handle))
    else:
        draw(fetch(os.environ["PROFILE_LOGIN"], os.environ["GITHUB_TOKEN"]))
