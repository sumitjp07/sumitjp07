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

THEMES = {
    "dark": dict(fg="#e6edf3", muted="#9198a1", line="#3d444d", bg="#0d1117",
                 merged="#a371f7", open="#3fb950", add="#3fb950", cut="#f85149"),
    "light": dict(fg="#1f2328", muted="#59636e", line="#c4cbd3", bg="#ffffff",
                  merged="#8250df", open="#1a7f37", add="#1a7f37", cut="#d1242f"),
}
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


def header_svg(prs, theme):
    """A git graph: one branch per pull request, merged ones rejoin main."""
    c = THEMES[theme]
    main_y, out = 328, []
    shown = sorted(prs, key=lambda p: p["created"])[-4:]  # oldest on the left
    slot = 1050 / max(len(shown), 1)

    def path(d, colour, delay, width=4, seconds=0.6):
        out.append(f'<path d="{d}" pathLength="1" fill="none" stroke="{colour}" stroke-width="{width}" '
                   f'stroke-linecap="round" class="draw" style="animation-duration:{seconds}s;animation-delay:{delay:.2f}s"/>')

    def dot(x, y, colour, delay, r=8, fill=None):
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill or colour}" stroke="{colour}" '
                   f'stroke-width="3.5" class="pop" style="animation-delay:{delay:.2f}s"/>')

    def text(x, y, body, size, colour, family=MONO, weight=400, delay=0.0):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{colour}" class="pop" style="animation-delay:{delay:.2f}s">{body}</text>')

    path(f"M40 {main_y} H1160", c["line"], 0, seconds=0.9)
    out.append(f'<path d="M1150 {main_y - 9} L1164 {main_y} L1150 {main_y + 9}" fill="none" stroke="{c["line"]}" '
               'stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    text(40, main_y + 30, "main", 19, c["muted"])
    dot(62, main_y, c["muted"], 0.1, r=7, fill=c["bg"])

    for i, pr in enumerate(shown):
        up = i % 2 == 0
        lane = main_y - 80 if up else main_y + 80
        start = 110 + i * slot
        run_from, run_to = start + 62, start + slot * 0.74
        delay = 0.5 + i * 0.45
        colour = c["merged"] if pr["merged"] else c["open"]
        branch = f"M{start:.0f} {main_y} C{start + 34:.0f} {main_y} {start + 28:.0f} {lane} {run_from:.0f} {lane} H{run_to:.0f}"
        if pr["merged"]:
            end = run_to + 62
            branch += f" C{run_to + 34:.0f} {lane} {run_to + 28:.0f} {main_y} {end:.0f} {main_y}"
        path(branch, colour, delay, seconds=0.9)
        dot(start, main_y, c["muted"], delay, r=7, fill=c["bg"])

        count = max(1, min(pr["commits"], 5))  # one dot per commit, at most five
        for n in range(count):
            dot(run_from + (run_to - run_from - 26) * (n + 0.5) / count, lane, colour, delay + 0.3 + n * 0.08, r=7, fill=c["bg"])

        if pr["merged"]:
            dot(run_to + 62, main_y, colour, delay + 0.85, r=11)
        else:
            out.append(f'<path d="M{run_to:.0f} {lane} C{run_to + 40:.0f} {lane} {run_to + 30:.0f} {main_y} {run_to + 68:.0f} {main_y}" '
                       f'fill="none" stroke="{colour}" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round" opacity="0.6"/>')
            out.append(f'<circle cx="{run_to:.0f}" cy="{lane}" r="11" fill="none" stroke="{colour}" stroke-width="3" class="pulse"/>')
            dot(run_to, lane, colour, delay + 0.8, r=10)

        name = f'{pr["repo"].split("/")[1]} #{pr["number"]}'
        x = min(run_from - 6, 1170 - len(name) * 13.4)
        top = lane - 56 if up else lane + 40
        text(x, top, escape(name), 22, c["fg"], weight=700, delay=delay + 0.4)
        stats = (f'<tspan fill="{colour}">{"merged" if pr["merged"] else "open"}</tspan>'
                 f'<tspan dx="14" fill="{c["add"]}">+{pr["additions"]:,}</tspan>'
                 f'<tspan dx="8" fill="{c["cut"]}">\u2212{pr["deletions"]:,}</tspan>')
        text(x, top + 27, stats, 19, c["muted"], delay=delay + 0.5)

    scale = min(86 / LETTERING["upm"], 1120 / LETTERING["width"])
    label = escape(f'{LETTERING["text"]}. {TAGLINE}')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 488" width="1200" height="488" role="img" aria-label="{label}">
<style>
.draw{{animation-name:draw;animation-timing-function:ease-in-out;animation-fill-mode:backwards}}
.pop{{animation:pop .35s ease-out backwards}}
.pulse{{transform-box:fill-box;transform-origin:center;opacity:.35;animation:pulse 2.4s ease-out 2.6s infinite}}
@keyframes draw{{from{{stroke-dasharray:1 1;stroke-dashoffset:1}}to{{stroke-dasharray:1 1;stroke-dashoffset:0}}}}
@keyframes pop{{from{{opacity:0}}}}
@keyframes pulse{{0%{{transform:scale(1);opacity:.8}}100%{{transform:scale(2.3);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.draw,.pop,.pulse{{animation:none}}}}
</style>
<path transform="translate(40 92) scale({scale:.5f})" fill="{c["fg"]}" d="{LETTERING["d"]}"/>
<text x="42" y="138" font-family="{SANS}" font-size="25" fill="{c["muted"]}">{escape(TAGLINE)}</text>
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
    for theme in THEMES:
        (ROOT / "assets" / f"header-{theme}.svg").write_text(header_svg(prs, theme), encoding="utf-8")
    readme = ROOT / "README.md"
    updated = re.sub(
        r"(<!-- PRS:START -->).*?(<!-- PRS:END -->)",
        lambda m: m.group(1) + "\n" + readme_table(prs) + "\n" + m.group(2),
        readme.read_text(encoding="utf-8"), flags=re.S)
    readme.write_text(updated, encoding="utf-8")
    print(f"Updated header and table from {len(prs)} pull requests.")


if __name__ == "__main__":
    main()
