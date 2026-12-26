#!/usr/bin/env python3
"""Refresh the live parts of the profile: assets/activity.svg and the commit list in README.md.

Standard library only. On any error it exits before writing, so the last good version stays up.
Offline test: python3 scripts/profile.py --data sample.json
"""
import datetime as dt
import html
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGIN = os.environ.get("GH_LOGIN", "ankitkr-04")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MAX_COMMITS, MAX_PER_REPO = 6, 2
# Markup, config and build files say little about what someone writes.
SKIP_LANGUAGES = {"HTML", "CSS", "SCSS", "Shell", "Batchfile", "Dockerfile", "Makefile", "CMake",
                  "PLpgSQL", "Jupyter Notebook", "Procfile"}

QUERY = """
query($login: String!, $since: GitTimestamp!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 30, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        name
        url
        pushedAt
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 15, since: $since) {
                nodes { messageHeadline url committedDate parents { totalCount } author { user { login } } }
              }
            }
          }
        }
      }
    }
  }
}
"""

BG, PANEL, EMPTY = "#0b1220", "#111b2e", "#17233a"
TEXT, MUTED, ICE, EMBER = "#e8eef7", "#93a4bd", "#7dd3fc", "#fb923c"
HEAT = ["#17233a", "#1f5f86", "#38a8db", "#f5a65b", "#f4623a"]
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def fetch():
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN, "since": since}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", body,
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json",
         "User-Agent": LOGIN})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors") or not payload.get("data", {}).get("user"):
        sys.exit("GitHub API error: " + json.dumps(payload.get("errors")))
    return payload["data"]["user"]


def shade(color, factor):
    return "#" + "".join(f"{min(255, int(int(color[i:i + 2], 16) * factor)):02x}" for i in (1, 3, 5))


def longest_streak(counts):
    best = run = 0
    for count in counts:
        run = run + 1 if count else 0
        best = max(best, run)
    return best


def languages(repos):
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%d")
    totals, colors = {}, {}
    for repo in repos:
        if repo["pushedAt"][:10] < cutoff or repo["name"].lower() == LOGIN.lower():
            continue
        for edge in (repo.get("languages") or {}).get("edges", []):
            name = edge["node"]["name"]
            if name not in SKIP_LANGUAGES:
                totals[name] = totals.get(name, 0) + edge["size"]
                colors[name] = edge["node"]["color"] or MUTED
    top = sorted(totals.items(), key=lambda item: -item[1])[:5]
    total = sum(size for _, size in top) or 1
    return [(name, size / total, colors[name]) for name, size in top]


def activity_svg(user):
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    weeks = [week["contributionDays"] for week in calendar["weeks"]]
    counts = [day["contributionCount"] for week in weeks for day in week]
    active = sum(1 for count in counts if count)
    busy = sorted(count for count in counts if count) or [1]
    cuts = [busy[min(len(busy) - 1, int(len(busy) * q))] for q in (.25, .5, .8)]
    peak = busy[-1]

    a, b, left, top = 12.6, 5.7, 44, 96  # isometric half-width, half-height, origin
    tiles, towers, months, month = [], [], "", ""
    for w, week in enumerate(weeks):
        bars = []
        first = dt.date.fromisoformat(week[0]["date"])
        if f"{first:%b}" != month and w < 51:
            month = f"{first:%b}"
            if w:
                months += f'<text x="{left + w * a - 20:.1f}" y="{top + (w + 6) * b + 15:.1f}" class="m">{month}</text>'
        for day in week:
            date = dt.date.fromisoformat(day["date"])
            d = (date.weekday() + 1) % 7
            count = day["contributionCount"]
            x, y = left + (w - d + 6) * a, top + (w + d) * b
            level = 0 if not count else 1 + sum(count > cut for cut in cuts)
            h = 0 if not count else 7 + 78 * math.sqrt(count / peak)
            base, half, deep = HEAT[level], a * .92, b * .92
            roof = f"M{x:.1f} {y - deep - h:.1f}l{half:.1f} {deep:.1f}l{-half:.1f} {deep:.1f}l{-half:.1f} {-deep:.1f}z"
            if not count:
                tiles.append(roof)
                continue
            bars.append(
                f'<path fill="{shade(base, .62)}" d="M{x - half:.1f} {y - h:.1f}v{h:.1f}l{half:.1f} {deep:.1f}v{-h:.1f}z"/>'
                f'<path fill="{shade(base, .8)}" d="M{x + half:.1f} {y - h:.1f}v{h:.1f}l{-half:.1f} {deep:.1f}v{-h:.1f}z"/>'
                f'<path fill="{base}" d="{roof}"/>')
        if bars:
            towers.append(f'<g class="w" style="animation-delay:{w * 22}ms">{"".join(bars)}</g>')

    stats = [(f"{calendar['totalContributions']:,}", "contributions"),
             (f"{collection['totalCommitContributions']:,}", "commits"),
             (str(active), "active days"), (str(longest_streak(counts)), "day longest streak")]
    stat_svg = "".join(
        f'<text x="{496 + (i % 2) * 160}" y="{70 + (i // 2) * 62}" class="n" fill="{EMBER if i == 0 else TEXT}">{value}</text>'
        f'<text x="{496 + (i % 2) * 160}" y="{90 + (i // 2) * 62}" class="l">{label}</text>'
        for i, (value, label) in enumerate(stats))

    langs, x, bar, legend = languages(user["repositories"]["nodes"]), 36.0, "", ""
    for i, (name, share, color) in enumerate(langs):
        width = 330 * share
        bar += f'<rect x="{x:.1f}" y="398" width="{max(width - 2, 1):.1f}" height="8" rx="2" fill="{color}"/>'
        x += width
        lx, ly = 36 + (i % 3) * 114, 428 + (i // 3) * 21
        legend += (f'<circle cx="{lx + 4}" cy="{ly - 4}" r="4" fill="{color}"/>'
                   f'<text x="{lx + 13}" y="{ly}" class="k">{html.escape(name)} {share:.0%}</text>')

    label = (f"{calendar['totalContributions']} contributions, {collection['totalCommitContributions']} commits "
             f"and {active} active days in the last 12 months")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 476" role="img" aria-label="{label}">
<style>
.n{{font:700 30px {MONO}}}.l{{font:14px {SANS};fill:{MUTED}}}.m{{font:11px {SANS};fill:#6f819c;text-anchor:middle}}.k{{font:12.5px {SANS};fill:{MUTED}}}.h{{font:600 16px {SANS};fill:{TEXT}}}
.w{{animation:rise .5s ease-out backwards}}@keyframes rise{{from{{transform:translateY(-10px)}}}}
@media (prefers-reduced-motion:reduce){{.w{{animation:none}}}}
</style>
<rect width="840" height="476" rx="14" fill="{BG}"/>
<text x="36" y="46" class="h">Last 12 months</text>
<path fill="{EMPTY}" d="{"".join(tiles)}"/>
{"".join(towers)}
{months}
{stat_svg}
<text x="36" y="384" class="k">Languages in repos I pushed to this year</text>
{bar}{legend}
</svg>
'''


def commit_lines(user):
    found = []
    for repo in user["repositories"]["nodes"]:
        target = (repo.get("defaultBranchRef") or {}).get("target") or {}
        if repo["name"].lower() == LOGIN.lower():
            continue
        mine = [c for c in target.get("history", {}).get("nodes", [])
                if c["parents"]["totalCount"] < 2
                and ((c["author"] or {}).get("user") or {}).get("login", "").lower() == LOGIN.lower()]
        found += [(c["committedDate"], repo, c) for c in mine[:MAX_PER_REPO]]
    found.sort(key=lambda item: item[0], reverse=True)
    lines = []
    for when, repo, commit in found[:MAX_COMMITS]:
        date = dt.datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(IST)
        title = commit["messageHeadline"]
        title = title if len(title) <= 76 else title[:75].rstrip() + "…"
        title = re.sub(r"([\\`*_\[\]<>|~#])", r"\\\1", title).replace("@", "@\u200b")
        lines.append(f"| {date.day}&nbsp;{date:%b} | [{repo['name']}]({repo['url']}) | [{title}]({commit['url']}) |")
    if not lines:
        sys.exit("No commits returned; keeping the current list")
    return "| Date | Repository | Commit |\n|:--|:--|:--|\n" + "\n".join(lines)


def main():
    if "--data" in sys.argv:
        user = json.loads(Path(sys.argv[sys.argv.index("--data") + 1]).read_text())
    else:
        user = fetch()
    svg, commits = activity_svg(user), commit_lines(user)
    readme = ROOT / "README.md"
    text, replaced = re.subn(r"(<!-- commits:start -->\n).*?(<!-- commits:end -->)",
                             lambda m: m[1] + commits + "\n" + m[2], readme.read_text(encoding="utf-8"), flags=re.S)
    if replaced != 1:
        sys.exit("Commit markers not found in README.md")
    (ROOT / "assets" / "activity.svg").write_text(svg, encoding="utf-8")
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
