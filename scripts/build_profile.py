#!/usr/bin/env python3
"""Draw the profile header from my public pull requests and refresh the README table.

Runs daily from .github/workflows/profile.yml. Standard library only.
Offline test: python3 scripts/build_profile.py prs.json
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

USER = "sumitjp07"
TAGLINE = "B.Tech CSE at PCU, Pune. Learning Python and AI/ML by sending real pull requests."

# One plain line per pull request. Anything not listed here shows its PR title.
NOTES = {
    "SathvikaSingoti/wizlets#18": "The dashboard now shows which phones are still getting ready",
    "Muneer320/klicky#524": "Documentation link and Markdown checks for CI, with tests",
    "imDarshanGK/AI-dev-assistant#1980": "Moves repeated file validation logic into shared helpers",
}

ROOT = Path(__file__).resolve().parent.parent
LETTERING = json.loads((ROOT / "scripts" / "lettering.json").read_text())

# The header is a dark panel on both GitHub themes.
BG, FG, MUTED, TRACK = "#0a0e17", "#f0f6fc", "#9198a1", "#3d444d"
PURPLE, GREEN, RED, BLUE = "#a371f7", "#3fb950", "#f85149", "#58a6ff"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def api(url):
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_pull_requests(limit=8):
    """Merged and open PRs to other people's repositories, newest first."""
    query = urllib.parse.urlencode({
        "q": f"is:pr is:public author:{USER} -user:{USER}",
        "sort": "created", "order": "desc", "per_page": 30,
    })
    found = []
    for item in api(f"https://api.github.com/search/issues?{query}")["items"]:
        merged = bool(item["pull_request"].get("merged_at"))
        if item["state"] == "closed" and not merged:
            continue  # closed without merging
        detail = api(item["pull_request"]["url"])
        found.append({
            "repo": item["repository_url"].split("/repos/")[1],
            "number": item["number"], "title": item["title"], "url": item["html_url"],
            "created": item["created_at"], "merged": bool(detail["merged_at"]),
            "commits": detail["commits"], "additions": detail["additions"],
            "deletions": detail["deletions"],
        })
        if len(found) == limit:
            break
    return found


def header_svg(prs):
    """A git graph on a dark panel: one branch per pull request, merged ones rejoin main."""
    main_y, out = 340, []
    shown = sorted(prs, key=lambda p: p["created"])[-4:]  # oldest on the left
    slot = 1020 / max(len(shown), 1)

    def draw(d, colour, delay, width, opacity=1.0):
        out.append(f'<path d="{d}" pathLength="1" fill="none" stroke="{colour}" stroke-width="{width}" '
                   f'stroke-opacity="{opacity}" stroke-linecap="round" class="draw" style="animation-delay:{delay:.2f}s"/>')

    def dot(x, y, colour, delay, r=7, fill=BG):
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill}" stroke="{colour}" stroke-width="3.5" '
                   f'class="pop" style="animation-delay:{delay:.2f}s"/>')

    def text(x, y, body, size, colour, delay, weight=400):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{colour}" class="pop" style="animation-delay:{delay:.2f}s">{body}</text>')

    def lights(d, colour, delay, seconds, count):
        """Small lights that keep travelling along a line."""
        for n in range(count):
            out.append(f'<g class="light" style="animation-delay:{delay:.2f}s">'
                       f'<circle r="10" fill="{colour}" opacity="0.35"/><circle r="4" fill="#ffffff"/>'
                       f'<animateMotion dur="{seconds}s" begin="-{seconds * n / count:.2f}s" repeatCount="indefinite" path="{d}"/></g>')

    main_line = f"M48 {main_y} H1150"
    draw(main_line, TRACK, 0, 4)
    out.append(f'<path d="M1140 {main_y - 9} L1154 {main_y} L1140 {main_y + 9}" fill="none" stroke="{TRACK}" '
               'stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    lights(main_line, BLUE, 1.0, 8, 2)
    text(48, main_y + 32, "main", 19, MUTED, 0)

    for i, pr in enumerate(shown):
        up = i % 2 == 0
        lane = main_y - 80 if up else main_y + 80
        start = 130 + i * slot
        run_from, run_to = start + 62, start + slot * 0.70
        delay = 0.5 + i * 0.45
        colour = PURPLE if pr["merged"] else GREEN
        branch = f"M{start:.0f} {main_y} C{start + 34:.0f} {main_y} {start + 28:.0f} {lane} {run_from:.0f} {lane} H{run_to:.0f}"
        if pr["merged"]:
            branch += f" C{run_to + 34:.0f} {lane} {run_to + 28:.0f} {main_y} {run_to + 62:.0f} {main_y}"
        draw(branch, colour, delay, 16, 0.2)  # soft glow under the line
        draw(branch, colour, delay, 4.5)
        dot(start, main_y, MUTED, delay)

        count = max(1, min(pr["commits"], 5))  # one dot per commit, at most five
        for n in range(count):
            dot(run_from + (run_to - run_from - 26) * (n + 0.5) / count, lane, colour, delay + 0.3 + n * 0.08)
        lights(branch, colour, delay + 1.0, 2.8, 2)

        if pr["merged"]:
            out.append(f'<circle cx="{run_to + 62:.0f}" cy="{main_y}" r="21" fill="{colour}" opacity="0.22"/>')
            dot(run_to + 62, main_y, colour, delay + 0.85, r=11, fill=colour)
        else:
            for wait in (2.4, 3.6):
                out.append(f'<circle cx="{run_to:.0f}" cy="{lane}" r="11" fill="none" stroke="{colour}" '
                           f'stroke-width="2.5" class="pulse" style="animation-delay:{wait}s"/>')
            dot(run_to, lane, colour, delay + 0.8, r=10, fill=colour)

        name = f'{pr["repo"].split("/")[1]} #{pr["number"]}'
        x = min(run_from - 6, 1170 - len(name) * 13.4)
        top = lane - 56 if up else lane + 42
        text(x, top, escape(name), 22, FG, delay + 0.4, weight=700)
        stats = (f'<tspan fill="{colour}">{"merged" if pr["merged"] else "open"}</tspan>'
                 f'<tspan dx="14" fill="{GREEN}">+{pr["additions"]:,}</tspan>'
                 f'<tspan dx="8" fill="{RED}">\u2212{pr["deletions"]:,}</tspan>')
        text(x, top + 27, stats, 19, MUTED, delay + 0.5)

    scale = min(86 / LETTERING["upm"], 1100 / LETTERING["width"])
    label = escape(f'{LETTERING["text"]}. {TAGLINE}')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 524" width="1200" height="524" role="img" aria-label="{label}">
<style>
.draw{{animation:draw .9s ease-in-out backwards}}
.pop{{animation:pop .35s ease-out backwards}}
.light{{animation:pop .5s ease-out backwards}}
.pulse{{transform-box:fill-box;transform-origin:center;opacity:0;animation:pulse 2.4s ease-out infinite}}
@keyframes draw{{from{{stroke-dasharray:1 1;stroke-dashoffset:1}}to{{stroke-dasharray:1 1;stroke-dashoffset:0}}}}
@keyframes pop{{from{{opacity:0}}}}
@keyframes pulse{{0%{{transform:scale(1);opacity:.85}}100%{{transform:scale(2.8);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.draw,.pop,.pulse{{animation:none}}.light{{display:none}}}}
</style>
<defs><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity="0.05"/></pattern></defs>
<rect x="1" y="1" width="1198" height="522" rx="16" fill="{BG}" stroke="{TRACK}" stroke-width="2"/>
<rect x="1" y="1" width="1198" height="522" rx="16" fill="url(#grid)"/>
<path transform="translate(48 106) scale({scale:.5f})" fill="{FG}" d="{LETTERING["d"]}"/>
<text x="50" y="152" font-family="{SANS}" font-size="25" fill="{MUTED}">{escape(TAGLINE)}</text>
{chr(10).join(out)}
</svg>
'''


def readme_table(prs):
    rows = ["| Pull request | What it does | Status |", "| :-- | :-- | :-- |"]
    for pr in sorted(sorted(prs, key=lambda p: p["created"], reverse=True), key=lambda p: not p["merged"]):
        note = NOTES.get(f'{pr["repo"]}#{pr["number"]}', pr["title"])
        note = escape(note, quote=False).replace("|", "\\|")
        status = "Merged" if pr["merged"] else "Open"
        rows.append(f'| [{pr["repo"].split("/")[1]} #{pr["number"]}]({pr["url"]}) | {note} | {status} |')
    return "\n".join(rows)


def main():
    prs = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else fetch_pull_requests()
    if not prs:
        print("No pull requests returned, leaving files as they are.")
        return
    svg = header_svg(prs)
    for theme in ("dark", "light"):
        (ROOT / "assets" / f"header-{theme}.svg").write_text(svg, encoding="utf-8")
    readme = ROOT / "README.md"
    updated = re.sub(
        r"(<!-- PRS:START -->).*?(<!-- PRS:END -->)",
        lambda m: m.group(1) + "\n" + readme_table(prs) + "\n" + m.group(2),
        readme.read_text(encoding="utf-8"), flags=re.S)
    readme.write_text(updated, encoding="utf-8")
    print(f"Updated header and table from {len(prs)} pull requests.")


if __name__ == "__main__":
    main()
