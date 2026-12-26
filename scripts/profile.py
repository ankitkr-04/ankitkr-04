#!/usr/bin/env python3
"""Redraw the live tiles of the profile: the city of commits and the latest-commits list.

Standard library only. On any error it exits before writing, so the last good version stays up.
Offline test: python3 scripts/profile.py --data sample.json
"""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path

import theme as T

LOGIN = os.environ.get("GH_LOGIN", "ankitkr-04")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MAX_COMMITS, MAX_PER_REPO = 6, 2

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


def city(user, width, phone):
    """The hero: every day with a commit is a building, taller and brighter the more was done that day."""
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = [week["contributionDays"] for week in calendar["weeks"]][-53:]
    counts = [day["contributionCount"] for week in weeks for day in week]
    busy = sorted(count for count in counts if count) or [1]
    cuts = [busy[min(len(busy) - 1, int(len(busy) * q))] for q in (.25, .5, .8)]
    peak = busy[-1]

    if phone:
        height, a, b, left, top, tall = 600, 6.15, 3.1, 28, 236, 74
    else:
        height, a, b, left, top, tall = 664, 12.6, 5.7, 46, 252, 118
    slope = b / a
    ridge = lambda x: top - b + (x - (left + 6 * a)) * slope      # far edge of the street, extended both ways

    tiles, towers, months, month = [], [], "", ""
    for w, week in enumerate(weeks):
        first = dt.date.fromisoformat(week[0]["date"])
        if f"{first:%b}" != month and w < 51:
            month = f"{first:%b}"
            if w and not (phone and first.month % 2):
                months += T.text(left + w * a - a * 1.4, top + (w + 6) * b + (15 if phone else 19), month, 11 if phone else 12,
                                 T.SOFT, 500, "middle")
        for day in week:
            d = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            count, x, y = day["contributionCount"], left + (w - d + 6) * a, top + (w + d) * b
            half, deep = a * .9, b * .9
            level = sum(count > cut for cut in cuts)
            h = 0 if not count else (.1 + .9 * math.sqrt(count / peak)) * tall
            roof = f"M{x:.1f} {y - deep - h:.1f}l{half:.1f} {deep:.1f}l{-half:.1f} {deep:.1f}l{-half:.1f} {-deep:.1f}z"
            if not count:
                tiles.append(roof)
                continue
            base = T.HEAT[level]
            wall = (f'<path fill="{shade(base, .56)}" d="M{x - half:.1f} {y - h:.1f}v{h:.1f}l{half:.1f} {deep:.1f}v{-h:.1f}z"/>'
                    f'<path fill="{shade(base, .8)}" d="M{x + half:.1f} {y - h:.1f}v{h:.1f}l{-half:.1f} {deep:.1f}v{-h:.1f}z"/>'
                    f'<path fill="{base}" d="{roof}"/>')
            pane, lights = half * .24, ""
            for row in range(int((h - 6) / (7 if phone else 10))):
                drop = (6 if phone else 9) + row * (7 if phone else 10)
                for side in (-1, 1):
                    for col in (.24, .62):
                        if (w * 7 + d * 3 + row * 5 + side + int(col * 10)) % 3 == 0:
                            continue
                        px = x + side * half * (1 - col) - (pane if side > 0 else 0)
                        py = y - h + drop + deep * col + (deep * .24 if side > 0 else 0)
                        lights += f"M{px:.1f} {py:.1f}l{pane:.1f} {-side * pane * slope:.1f}v{pane * 1.7:.1f}l{-pane:.1f} {side * pane * slope:.1f}z"
            if lights:
                wall += f'<path class="l{(w + d) % 4}" fill="{T.SUN}" d="{lights}"/>'
            towers.append(wall)

    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .34, .72, 1), T.SKY))
    radius = 16
    body = (f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
            f'<clipPath id="c"><path d="M0 {height + 4}V{radius}a{radius} {radius} 0 0 1 {radius}-{radius}H{width - radius}'
            f'a{radius} {radius} 0 0 1 {radius} {radius}V{height + 4}z"/></clipPath></defs><g clip-path="url(#c)">'
            f'{T.rect(0, 0, width, height, "url(#s)")}')
    sx, sy, sr = (318, 236, 62) if phone else (648, 250, 104)
    body += (f'<circle cx="{sx}" cy="{sy}" r="{sr * 1.55:g}" fill="{T.SUN}" opacity=".16"/>'
             f'<circle cx="{sx}" cy="{sy}" r="{sr * 1.25:g}" fill="{T.SUN}" opacity=".22"/><circle cx="{sx}" cy="{sy}" r="{sr}" fill="{T.SUN}"/>')
    k = .5 if phone else 1
    clouds = [(.62, 150, 190), (.76, 172, 120), (.5, 318, 150)] if not phone else [(.6, 190, 170), (.7, 262, 120)]
    body += "".join(f'<rect class="c{i % 2}" x="{width * cx:g}" y="{cy}" width="{cw * k:g}" height="{9 * k + 2:g}" rx="6" fill="{T.CREAM}" opacity=".55"/>'
                    for i, (cx, cy, cw) in enumerate(clouds))
    # far hills, then the hillside the city stands on
    body += (f'<path fill="#a23563" opacity=".7" d="M0 {ridge(0) - 34:.1f}Q{width * .22:g} {ridge(width * .22) - 74:.1f} {width * .45:g} '
             f'{ridge(width * .45) - 18:.1f}T{width} {ridge(width) - 40:.1f}V{height}H0z"/>'
             f'<path fill="{T.GROUND[0]}" d="M0 {ridge(0):.1f}L{width} {ridge(width):.1f}V{height + 4}H0z"/>')
    x0, y0, span = left - a, top + 6 * b, len(weeks)
    body += (f'<path fill="{T.GRID}" d="M{x0:.1f} {y0:.1f}l{7 * a:.1f} {-7 * b:.1f}l{span * a:.1f} {span * b:.1f}l{-7 * a:.1f} {7 * b:.1f}z"/>'
             f'<path fill="{T.SURFACE}" d="{"".join(tiles)}"/>{"".join(towers)}{months}')

    pad = 24 if phone else 40
    body += T.text(pad, 78 if phone else 112, "Ankit Kumar", 54 if phone else 88, T.INK, 700, extra=' letter-spacing="-.035em"')
    if phone:
        body += T.text(pad, 110, "Full-stack engineer, mostly backend", 18, T.INK, 600)
    else:
        body += T.text(pad + 3, 152, "Full-stack engineer, mostly backend", 25, T.INK, 600)

    collection = user["contributionsCollection"]
    stats = [(f"{calendar['totalContributions']:,}", "contributions in 12 months"), (f"{collection['totalCommitContributions']:,}", "commits"),
             (str(sum(1 for c in counts if c)), "active days"), (str(longest_streak(counts)), "days, longest streak")]
    for i, (value, label) in enumerate(stats):
        if phone:
            x, y = pad + (i % 2) * 150, 476 + (i // 2) * 66
        else:
            x, y = pad + (0 if i % 2 == 0 else 214), 528 + (i // 2) * 74
        body += T.text(x, y, value, 34 if phone else 44, T.AMBER if i == 0 else T.CREAM, 700, extra=' letter-spacing="-.02em"')
        body += T.text(x, y + (19 if phone else 22), label.replace(" in 12 months", "") if phone else label, 13 if phone else 14.5, T.SOFT, 500)
    return height, body + "</g>"


CITY_CSS = (".l0,.l1,.l2,.l3{opacity:.85}.l1{animation:t 7s ease-in-out infinite}.l2{animation:t 9s ease-in-out 2s infinite}"
            ".l3{animation:t 11s ease-in-out 4s infinite}@keyframes t{50%{opacity:.3}}"
            ".c0{animation:m 40s ease-in-out infinite alternate}.c1{animation:m 55s ease-in-out infinite alternate-reverse}"
            "@keyframes m{from{transform:translateX(-24px)}to{transform:translateX(24px)}}")


def recent(user):
    found = []
    for repo in user["repositories"]["nodes"]:
        target = (repo.get("defaultBranchRef") or {}).get("target") or {}
        if repo["name"].lower() == LOGIN.lower():
            continue
        mine = [c for c in target.get("history", {}).get("nodes", [])
                if c["parents"]["totalCount"] < 2
                and ((c["author"] or {}).get("user") or {}).get("login", "").lower() == LOGIN.lower()]
        found += [(c["committedDate"], repo["name"], c) for c in mine[:MAX_PER_REPO]]
    found.sort(key=lambda item: item[0], reverse=True)
    if len(found) < MAX_COMMITS:
        sys.exit("Fewer commits than expected; keeping the current list")
    return found[:MAX_COMMITS]


def commit_row(when, repo, title, position):
    date = dt.datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(IST)
    kind, _, rest = title.partition(": ")
    title = rest if rest and re.fullmatch(r"[a-z]+(\([\w./ -]+\))?!?", kind) else title
    title = title[:1].upper() + title[1:]
    stamp = f"{date.day} {date:%b}"

    def paint(width, phone):
        height, pad = (74, 24) if phone else (58, 40)
        first, last = position == 0, position == MAX_COMMITS - 1
        mid, x = height / 2, pad + 5
        body = T.rect(0, 0, width, height, T.GROUND[1])
        body += (f'<path d="M{x} {mid if first else 0:g}V{mid if last else height:g}" stroke="{T.HEAT[0]}" stroke-width="2"/>'
                 f'<circle cx="{x}" cy="{mid:g}" r="5.5" fill="{T.AMBER if first else T.GROUND[1]}" stroke="{T.AMBER if first else T.HEAT[1]}" stroke-width="2.5"/>')
        if first:
            body += f'<circle class="p" cx="{x}" cy="{mid:g}" r="5.5" fill="none" stroke="{T.AMBER}" stroke-width="2"/>'
        start, end = pad + 28, width - pad
        if phone:
            body += T.text(start, 31, T.fit(title, 15.5, 500, end - start), 15.5, T.CREAM, 500)
            body += T.text(start, 53, repo, 13.5, T.AMBER, 600) + T.text(end, 53, stamp, 13.5, T.SOFT, 400, "end")
        else:
            body += T.text(start, mid + 6, T.fit(repo, 17, 600, 158), 17, T.AMBER, 600)
            body += T.text(start + 172, mid + 6, T.fit(title, 17, 500, end - start - 172 - 74), 17, T.CREAM, 500)
            body += T.text(end, mid + 6, stamp, 15, T.SOFT, 400, "end")
        return height, body
    return paint, f"{stamp}, {repo}: {title}"


def main():
    if "--data" in sys.argv:
        user = json.loads(Path(sys.argv[sys.argv.index("--data") + 1]).read_text())
    else:
        user = fetch()
    commits = recent(user)
    readme = T.ROOT / "README.md"
    collection = user["contributionsCollection"]
    hero = ("Ankit Kumar, full-stack engineer, mostly backend. A city at sunset where every building is a day with commits: "
            f"{collection['contributionCalendar']['totalContributions']:,} contributions and "
            f"{collection['totalCommitContributions']:,} commits in the last 12 months.")
    rows = [(commit_row(when, repo, c["messageHeadline"], i), c["url"]) for i, (when, repo, c) in enumerate(commits)]
    page = readme.read_text(encoding="utf-8")
    for mark, new in (("hero", T.tile("hero", hero)),
                      ("commits", "\n".join(T.tile(f"commit-{i + 1}", label, url=url) for i, ((_, label), url) in enumerate(rows)))):
        page, found = re.subn(rf"(<!-- {mark}:start -->\n).*?(<!-- {mark}:end -->)", lambda m: m[1] + new + "\n" + m[2], page, flags=re.S)
        if found != 1:
            sys.exit(f"Markers for {mark} not found in README.md")
    T.draw("hero", hero, lambda w, phone: city(user, w, phone), css=CITY_CSS, live=True)
    for i, ((paint, label), _) in enumerate(rows):
        T.draw(f"commit-{i + 1}", label, paint, live=True,
               css=".p{transform-box:fill-box;transform-origin:center;animation:q 2.4s ease-out infinite}@keyframes q{to{transform:scale(2.6);opacity:0}}")
    readme.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
