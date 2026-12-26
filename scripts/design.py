#!/usr/bin/env python3
"""Draw the fixed tiles of the poster and lay out README.md. Run it after changing text or colours, then
run profile.py to fill in the live tiles. Installing fontTools and brotli makes the files smaller."""
import theme as T
from theme import AMBER, CORAL, CREAM, FULL, GROUND, HALF, HEAT, QUARTER, SOFT, rect, text

GITHUB = "https://github.com/ankitkr-04/"
CHAMBER = "#38163f"
ROWS = []


def add(name, label, painter, sizes=FULL, url="", css=""):
    T.draw(name, label, painter, sizes, css)
    share = {FULL: "100%", HALF: "50%", QUARTER: "25%"}[sizes]
    ROWS.append((share, T.tile(name, label, share, url)))


def links():
    for name, url in (("Portfolio", "https://ankitkr.dev"), ("LinkedIn", "https://linkedin.com/in/ankitkr04"),
                      ("Medium", "https://medium.com/@ak0182274"), ("Email", "mailto:ak0182274@gmail.com")):
        def paint(w, phone, name=name):
            h, size = (52, 13) if phone else (66, 17)
            first, last = name == "Portfolio", name == "Email"
            left, right = (24 if phone else 40) if first else (5 if phone else 7), (24 if phone else 40) if last else (5 if phone else 7)
            if phone:
                left, right = (14 if first else 4), (14 if last else 4)
            box = w - left - right
            body = rect(0, 0, w, h, GROUND[0]) + rect(left, 8, box, h - 16, "none", (h - 16) / 2, f' stroke="{HEAT[1]}" stroke-width="1.6"')
            return h, body + text(left + box / 2, h / 2 + size * .35, name, size, CREAM, 600, "middle")
        add(f"link-{name.lower()}", name, paint, QUARTER, url)


def intro():
    lead = "I like problems that only show up under pressure."
    rest = ("Two people buying the same seat. A payment that arrives too late. An AI answer that has to be checked before anyone "
            "reads it. Most days that means Java, Spring Boot and PostgreSQL, with React and Next.js on top. I learn by building "
            "the thing, measuring it, and writing down where I was wrong.")

    def paint(w, phone):
        pad, big, small = (24, 23, 16) if phone else (40, 29.5, 19)
        y, body = (44 if phone else 62), ""
        for line in T.wrap(lead, big, 600, w - pad * 2):
            body += text(pad, y, line, big, CREAM, 600, extra=' letter-spacing="-.015em"')
            y += big * 1.22
        y += 4 if phone else 6
        for line in T.wrap(rest, small, 400, w - pad * 2 - (0 if phone else 60)):
            body += text(pad, y, line, small, "#e6c9d2")
            y += small * 1.55
        return round(y + 8), rect(0, 0, w, round(y + 8), GROUND[0]) + body
    add("intro", f"{lead} {rest}", paint)


def heading(name, title, note, above, below, phase=0):
    def paint(w, phone):
        pad, h, size = (24, 96, 25) if phone else (40, 124, 34)
        body = rect(0, 0, w, h, above) + T.wave(w, 24, 12 if phone else 18, below, h, phase)
        body += text(pad, h - (20 if phone else 26), title, size, CREAM, 700, extra=' letter-spacing="-.02em"')
        if note:
            body += text(w - pad, h - (22 if phone else 28), note, 12.5 if phone else 15, SOFT, 500, "end")
        return h, body
    add(name, title, paint)


def tomato():
    title, desc = "Tomato Live", "Food delivery dispatch, live tracking and AI support answers"
    stats = [("0", "double assignments in 300 orders over 2 minutes"), ("0.11 s", "median time to the first rider offer"),
             ("1,000/s", "rider pings, 95% answered in under 3 ms")]

    def paint(w, phone):
        pad, h = (24, 330) if phone else (40, 292)
        edge = 12 if phone else 24
        body = rect(0, 0, w, h, GROUND[2]) + rect(edge, 8, w - edge * 2, h - 16, CHAMBER, 14)
        cx, cy, s = (346, 78, .62) if phone else (714, 84, .78)
        riders = [(26, -52), (82, -14), (52, 50), (-54, 44), (-74, -36)]
        body += (f'<circle cx="{cx}" cy="{cy}" r="{70 * s:g}" fill="none" stroke="{HEAT[1]}" stroke-width="1.5"/>'
                 f'<circle class="r" cx="{cx}" cy="{cy}" r="{70 * s:g}" fill="none" stroke="{AMBER}" stroke-width="2"/>'
                 f'<path d="M{cx} {cy}l{26 * s:g} {-52 * s:g}" stroke="{AMBER}" stroke-width="3" stroke-linecap="round"/>')
        for i, (dx, dy) in enumerate(riders):
            body += f'<circle cx="{cx + dx * s:g}" cy="{cy + dy * s:g}" r="{8 * s + 1:g}" fill="{AMBER if i == 0 else HEAT[1]}"/>'
        body += rect(cx - 12 * s, cy - 12 * s, 24 * s, 24 * s, CORAL, 6 * s)
        x = pad + (4 if phone else 12)
        body += text(x, 50 if phone else 62, title, 25 if phone else 34, CREAM, 700, extra=' letter-spacing="-.02em"')
        y = 76 if phone else 92
        for line in T.wrap(desc, 15 if phone else 17.5, 400, 236 if phone else 520):
            body += text(x, y, line, 15 if phone else 17.5, "#e6c9d2")
            y += 21
        for i, (value, caption) in enumerate(stats):
            if phone:
                top = 152 + i * 46
                body += text(x, top + 8, value, 25, AMBER, 700, extra=' letter-spacing="-.02em"')
                for k, line in enumerate(T.wrap(caption, 13.5, 400, 238)):
                    body += text(x + 108, top - 2 + k * 17, line, 13.5, SOFT)
            else:
                left = x + i * 246
                body += text(left, 186, value, 38, AMBER, 700, extra=' letter-spacing="-.025em"')
                for k, line in enumerate(T.wrap(caption, 14.5, 400, 218)):
                    body += text(left, 211 + k * 19, line, 14.5, SOFT)
        if phone:
            body += text(x, 302, "Java 27, Spring Boot 4, PostgreSQL 19", 13.5, CREAM, 500)
        else:
            body += text(x, 262, "Java 27, Spring Boot 4, PostgreSQL 19, Docker", 14.5, CREAM, 500)
        return h, body
    add("tomato", f"{title}: {desc}. No double assignments in 300 orders over 2 minutes, 0.11 s median time to the first rider offer, "
        "1,000 rider pings per second with 95% answered in under 3 ms. Java 27, Spring Boot 4, PostgreSQL 19, Docker.", paint,
        url=GITHUB + "tomato",
        css=".r{transform-box:fill-box;transform-origin:center;animation:r 3.6s ease-out infinite}@keyframes r{0%{transform:scale(.15);opacity:1}70%,to{transform:scale(1);opacity:0}}")


def half(w, phone, side, h):
    """Background for a half-width tile, with the chamber's outer margin on the correct side."""
    outer, inner = (12, 4) if phone else (24, 7)
    left, right = (outer, inner) if side == "left" else (inner, outer)
    return left, w - left - right, rect(0, 0, w, h, GROUND[2])


def buttons():
    for side, name, short, url in (("left", "Try it live", "Try it live", "https://tomato.ankitkr.dev"),
                                   ("right", "How I directed a coding agent", "How I used AI", GITHUB + "tomato#how-ai-was-used")):
        def paint(w, phone, side=side, name=name, short=short):
            h = 48 if phone else 60
            x, box, body = half(w, phone, side, h)
            label, size = (short, 13.5) if phone else (name, 16.5)
            wide = T.measure(label, size, 600) + 20
            body += rect(x, 5, box, h - 14, "none", 12, f' stroke="{HEAT[1]}" stroke-width="1.6"')
            start = x + (box - wide) / 2
            return h, body + text(start, h / 2 + size * .35 - 2, label, size, CREAM, 600) + T.arrow(start + wide - 11, h / 2 + 3, AMBER, 8)
        add(f"tomato-{side}", f"Tomato Live: {name}", paint, HALF, url)


def seats(x, y, s):
    return "".join(rect(x + c * 17 * s, y + r * 17 * s, 12 * s, 12 * s, AMBER if (r, c) == (2, 3) else HEAT[0], 3 * s) for r in range(4) for c in range(5))


def bars(x, y, s):
    return "".join(rect(x + i * 14 * s, y + (66 - h) * s, 9 * s, h * s, AMBER if i == 0 else HEAT[1 if i < 3 else 0], 2.5 * s)
                   for i, h in enumerate((66, 50, 41, 30, 21, 13)))


def loop(x, y, s):
    cx, cy, r = x + 40 * s, y + 32 * s, 29 * s
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="none" stroke="{HEAT[0]}" stroke-width="{8 * s:g}"/>'
            f'<circle class="o" cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="none" stroke="{AMBER}" stroke-width="{8 * s:g}" stroke-linecap="round" '
            f'stroke-dasharray="{r * 1.2:g} {r * 5.0832:g}"/>')


def layers(x, y, s):
    return "".join(rect(x + (80 - w) / 2 * s, y + i * 17 * s, w * s, 11 * s, c, 3.5 * s)
                   for i, (w, c) in enumerate(((26, AMBER), (44, HEAT[2]), (62, HEAT[1]), (80, HEAT[0]))))


def cards():
    items = [
        ("ticketledger", "TicketLedger", "Cinema booking and payments", "1 seat, 1 sale", "even when the payment arrives late",
         "Java 25, Spring Boot 4, Stripe", seats, GITHUB + "ticket-ledger"),
        ("ranker", "candidate-ranker", "Ranks 100,000 people for one job", "< 0.2 s", "on a CPU, after an LLM pass",
         "Python, Polars, vLLM", bars, GITHUB + "candidate-ranker-v2"),
        ("axiom", "Axiom", "Redis-compatible server", "81K GET/s", "on one event loop with 50 clients", "Java 24, NIO, RESP", loop, GITHUB + "axiom"),
        ("stratadb", "StrataDB", "Storage engine in progress", "13.2M writes/s", "in the lock-free table, 4 threads",
         "C++26, CMake, ThreadSanitizer", layers, GITHUB + "strata-db")]
    for i, (name, title, desc, value, caption, stack, art, url) in enumerate(items):
        def paint(w, phone, i=i, title=title, desc=desc, value=value, caption=caption, stack=stack, art=art):
            h = 238 if phone else 226
            x, box, body = half(w, phone, "right" if i % 2 else "left", h)
            body += rect(x, 7, box, h - 14, CHAMBER, 14)
            x += 14 if phone else 24
            inner = box - (28 if phone else 48)
            if phone:
                body += text(x, 38, title, 18, CREAM, 700, extra=' letter-spacing="-.015em"')
                y = 58
                for line in T.wrap(desc, 13, 400, inner):
                    body += text(x, y, line, 13, "#e6c9d2")
                    y += 17
                body += art(x, 96, .62) + text(x, 168, T.fit(value, 20, 700, inner), 20, AMBER, 700, extra=' letter-spacing="-.02em"')
                y = 186
                for line in T.wrap(caption, 12.5, 400, inner):
                    body += text(x, y, line, 12.5, SOFT)
                    y += 16
            else:
                body += text(x, 48, title, 24, CREAM, 700, extra=' letter-spacing="-.015em"') + text(x, 73, desc, 16, "#e6c9d2")
                body += art(x + inner - 80, 96, 1) + text(x, 128, value, 30, AMBER, 700, extra=' letter-spacing="-.025em"')
                for k, line in enumerate(T.wrap(caption, 14.5, 400, inner - 104)):
                    body += text(x, 151 + k * 18, line, 14.5, SOFT)
                body += text(x, 199, stack, 14, CREAM, 500)
            return h, body
        add(name, f"{title}: {desc}. {value}, {caption}. {stack}.", paint, HALF, url,
            ".o{transform-box:fill-box;transform-origin:center;animation:o 2.6s linear infinite}@keyframes o{to{transform:rotate(360deg)}}")


def site():
    title, desc = "ankitkr.dev", "My own site, from the 3D scene down to the database"
    stack = "Next.js 16, React 19, TypeScript, Three.js, PostgreSQL"

    def paint(w, phone):
        h, edge = (180, 12) if phone else (150, 24)
        body = rect(0, 0, w, h, GROUND[2]) + rect(edge, 7, w - edge * 2, h - 18, CHAMBER, 14)
        x = edge + (16 if phone else 28)
        body += text(x, 45 if phone else 58, title, 21 if phone else 28, CREAM, 700, extra=' letter-spacing="-.02em"')
        y = 69 if phone else 85
        for line in T.wrap(desc, 15 if phone else 17, 400, 230 if phone else 520):
            body += text(x, y, line, 15 if phone else 17, "#e6c9d2")
            y += 20
        for line in T.wrap(stack, 13.5 if phone else 14.5, 500, 250 if phone else 560):
            body += text(x, y + (4 if phone else 6), line, 13.5 if phone else 14.5, CREAM, 500)
            y += 18
        s = .74 if phone else 1
        cx, cy = (344, 80) if phone else (716, 71)
        for dx, dy, size in ((0, 0, 40), (-38, 22, 17), (38, 24, 13)):
            k, half_h = size * s, size * s * .56
            px, py = cx + dx * s, cy + dy * s
            body += (f'<path fill="{HEAT[3]}" d="M{px:g} {py - k:g}l{k:g} {half_h:g}l{-k:g} {half_h:g}l{-k:g}-{half_h:g}z"/>'
                     f'<path fill="{HEAT[2]}" d="M{px - k:g} {py - k + half_h:g}l{k:g} {half_h:g}v{k * .95:g}l{-k:g}-{half_h:g}z"/>'
                     f'<path fill="{HEAT[1]}" d="M{px + k:g} {py - k + half_h:g}l{-k:g} {half_h:g}v{k * .95:g}l{k:g}-{half_h:g}z"/>')
        return h, body
    add("site", f"{title}: {desc}. {stack}.", paint, url="https://ankitkr.dev")


def strata():
    """The stack as layers of ground. The backend layer is the thickest, because that is where most of the work is."""
    bands = [("Frontend", "TypeScript, React, Next.js, Tailwind CSS, Three.js", "#a43f61", 1),
             ("Backend", "Java, Spring Boot, REST, WebSocket, SSE, JWT", "#81305c", 1.7),
             ("AI", "Python, Gemini API, RAG, vLLM, output validation", "#642552", 1),
             ("Data", "PostgreSQL, SQL, Redis, Flyway, Polars", "#491a43", 1),
             ("Tooling", "Docker, Linux, AWS, Azure, Testcontainers, k6", "#321036", 1)]

    def paint(w, phone):
        pad, unit = (24, 78) if phone else (40, 72)
        h = round(sum(unit * b[3] for b in bands)) + 14
        body, y = rect(0, 0, w, h, GROUND[2]), 14
        for i, (name, items, colour, thick) in enumerate(bands):
            tall, main = unit * thick, thick > 1
            body += T.wave(w, y, 9 if phone else 13, colour, h, i)
            mid = y + tall / 2
            if phone:
                size = 17 if main else 15
                lines = T.wrap(items, size, 500, w - pad * 2)
                top = mid - (len(lines) * size * 1.3 + 20) / 2 + 14
                body += text(pad, top, name, 14 if not main else 20, "#ffc88a", 700)
                for k, line in enumerate(lines):
                    body += text(pad, top + (24 if main else 20) + k * size * 1.3, line, size, CREAM, 500)
            else:
                body += text(pad, mid + (11 if main else 7), name, 30 if main else 18, "#ffc88a", 700, extra=' letter-spacing="-.015em"')
                body += text(pad + 172, mid + (9 if main else 7), items, 24 if main else 18, CREAM, 600 if main else 500)
            y += tall
        return h, body
    add("stack", ". ".join(f"{n}: {i}" for n, i, _, _ in bands) + ".", paint)


def writing():
    base = "https://medium.com/@ak0182274/"
    posts = [("Hitting 13 million writes a second with a lock-free skip list", "hitting-13-million-writes-sec-engineering-a-lock-free-skiplist-in-c-26-4ec47bcb6c93"),
             ("Why my lock-free arena was slower than new, and what fixed it", "why-my-lock-free-arena-was-slower-than-new-and-how-tlab-fixed-it-5b86fed4c766"),
             ("Building memory safety before the skip list", "before-the-skiplist-building-the-memory-safety-foundation-for-a-c-26-storage-engine-e187caa4a04a")]
    for i, (title, slug) in enumerate(posts):
        def paint(w, phone, title=title, i=i):
            pad, size = (24, 16) if phone else (40, 20)
            lines = T.wrap(title, size, 500, w - pad * 2 - 40)
            h = round(34 + len(lines) * size * 1.3)
            body = rect(0, 0, w, h, GROUND[3])
            if i:
                body += rect(pad, 0, w - pad * 2, 1, "#43204b")
            y = (h - len(lines) * size * 1.3) / 2 + size
            for line in lines:
                body += text(pad, y, line, size, CREAM, 500)
                y += size * 1.3
            return h, body + T.arrow(w - pad - 11, h / 2 + 5, AMBER, 10)
        add(f"post-{i + 1}", title, paint, url=base + slug)


def contests():
    heads = [("Codeforces", "1663", "Expert", "https://codeforces.com/profile/Ankit_Kr04"),
             ("LeetCode", "1719", "contest rating", "https://leetcode.com/u/ankitkr_04")]

    def line(w, phone):
        pad = 24 if phone else 40
        value = "I solve algorithm problems too. Rank 15 of 669,000+ in TCS CodeVita Season 13."
        size = 15 if phone else 18
        lines = T.wrap(value, size, 500, w - pad * 2)
        h = round((62 if phone else 78) + len(lines) * size * 1.4)
        body = rect(0, 0, w, h, GROUND[3]) + T.wave(w, 26, 12 if phone else 18, GROUND[4], h, 1)
        for k, part in enumerate(lines):
            body += text(pad, (62 if phone else 78) + k * size * 1.4, part, size, CREAM, 500)
        return h, body
    add("contests", "I solve algorithm problems too. Global rank 15 of 669,000+ in TCS CodeVita Season 13.", line)
    for i, (name, value, note, url) in enumerate(heads):
        def paint(w, phone, name=name, value=value, note=note, i=i):
            h, size = (62, 15) if phone else (78, 18)
            pad = (24 if phone else 40) if i == 0 else 0
            r = 16
            corner = (f"M0-4H{w + 4}V{h}H{r}a{r} {r} 0 0 1-{r}-{r}z" if i == 0 else f"M-4-4H{w}V{h - r}a{r} {r} 0 0 1-{r} {r}H-4z")
            y = 26 if phone else 30
            body = f'<path fill="{GROUND[4]}" d="{corner}"/>'
            body += text(pad, y, value, size, AMBER, 700)
            if phone:
                return h, body + text(pad + T.measure(value, size, 700) + 8, y, name, size - 1, CREAM, 500)
            return h, body + text(pad + T.measure(value, size, 700) + 10, y, f"{name}, {note}", size, CREAM, 500)
        add(f"rating-{i + 1}", f"{name} {value}, {note}", paint, HALF, url)


def layout():
    lines, pair, need = [], "", 0
    for share, markup in ROWS:
        pair += markup
        need += int(share.rstrip("%"))
        if need == 100:
            lines.append(pair)
            pair, need = "", 0
    cut = next(i for i, line in enumerate(lines) if "head-projects" in line)
    page = ["<div>", "<!-- hero:start -->", "<!-- hero:end -->", *lines[:cut], "<!-- commits:start -->", "<!-- commits:end -->", *lines[cut:], "</div>"]
    (T.ROOT / "README.md").write_text("\n".join(page) + "\n", encoding="utf-8")


if __name__ == "__main__":
    links()
    intro()
    heading("head-commits", "Latest commits", "live from GitHub", GROUND[0], GROUND[1])
    heading("head-projects", "Projects", "", GROUND[1], GROUND[2], 1)
    tomato()
    buttons()
    cards()
    site()
    strata()
    heading("head-writing", "Writing", "", "#321036", GROUND[3])
    writing()
    contests()
    layout()
