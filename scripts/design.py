#!/usr/bin/env python3
"""Draw the fixed artwork in assets/. Run it only after changing the text or colours below."""
import html
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
BG, PANEL, LINE = "#0b1220", "#111b2e", "#22324d"
TEXT, MUTED, ICE, COLD, EMBER, HOT = "#e8eef7", "#93a4bd", "#7dd3fc", "#1f5f86", "#fb923c", "#f4623a"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
e = html.escape


def save(name, width, height, body, label, css=""):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{e(label)}">'
        f'<style>.t{{font:700 21px {SANS};fill:{TEXT}}}.d{{font:14.5px {SANS};fill:{MUTED}}}'
        f'.n{{font:700 25px {MONO};fill:{EMBER}}}.s{{font:13px {SANS};fill:{MUTED}}}.k{{font:13px {MONO};fill:{ICE}}}{css}</style>'
        f'{body}</svg>\n', encoding="utf-8")


def header():
    """One request travels from the screen to the database and warms each part it reaches."""
    stops = ["Interface", "API", "Rules", "Queue", "Database", "AI", "Check"]
    width, gap, top = 94, 18.33, 176
    body = [f'<rect width="840" height="262" rx="14" fill="{BG}"/>']
    start, end = .06, .72
    mid = top + 23
    for i, name in enumerate(stops):
        x = 36 + i * (width + gap)
        at = start + (end - start) * i / (len(stops) - 1)
        warm = HOT if i == len(stops) - 1 else EMBER
        if i:
            before = at - (end - start) / (len(stops) - 1) * .75
            body.append(f'<path d="M{x - gap:.1f} {mid}h{gap}" stroke="{LINE}" stroke-width="3"/>'
                        f'<path d="M{x - gap:.1f} {mid}h{gap}" stroke="{EMBER}" stroke-width="3" stroke-dasharray="{gap}" stroke-dashoffset="{gap}">'
                        f'<animate attributeName="stroke-dashoffset" dur="7s" repeatCount="indefinite" values="{gap};{gap};0;0;{gap}" '
                        f'keyTimes="0;{before:.3f};{at:.3f};.95;1"/></path>')
        body.append(f'<rect x="{x:.1f}" y="{top}" width="{width}" height="46" rx="10" fill="{PANEL}" stroke="{COLD}" stroke-width="2">'
                    f'<animate attributeName="stroke" dur="7s" repeatCount="indefinite" values="{COLD};{COLD};{warm};{warm};{COLD}" '
                    f'keyTimes="0;{max(at - .02, .001):.3f};{at + .01:.3f};.95;1"/></rect>'
                    f'<text x="{x + width / 2:.1f}" y="{top + 28}" class="stop" text-anchor="middle">{name}</text>')
    body.append('<text x="36" y="78" class="name">Ankit Kumar</text>'
                '<text x="36" y="114" class="role">Full-stack engineer, mostly backend. Always learning the next thing.</text>')
    save("header.svg", 840, 262, "".join(body),
         "Ankit Kumar, full-stack engineer, mostly backend. Always learning the next thing.",
         f'.name{{font:700 48px {SANS};fill:{TEXT};letter-spacing:-1px}}.role{{font:19px {SANS};fill:{ICE}}}'
         f'.stop{{font:600 14px {SANS};fill:{TEXT}}}')


def card(name, side, title, desc, number, caption, stack, art, label):
    """Half-width card. The gap between cards is part of the image, so two at 50% always fit one row."""
    body = (f'<g transform="translate({8 if side == "right" else 0} 0)"><rect width="412" height="190" rx="14" fill="{PANEL}"/>{art}'
            f'<text x="24" y="42" class="t">{e(title)}</text><text x="24" y="66" class="d">{e(desc)}</text>'
            f'<text x="24" y="114" class="n">{e(number)}</text><text x="24" y="135" class="s">{e(caption)}</text>'
            f'<text x="24" y="168" class="k">{e(stack)}</text></g>')
    save(name, 420, 200, body, label)


def tomato():
    riders = [(708, 52), (772, 88), (746, 158), (640, 150), (622, 66)]
    ox, oy = 694, 108
    art = f'<circle cx="{ox}" cy="{oy}" r="30" fill="none" stroke="{ICE}" stroke-width="1.5" opacity=".25"/>'
    art += (f'<circle cx="{ox}" cy="{oy}" r="66" fill="none" stroke="{ICE}" stroke-width="1.5" opacity=".18">'
            f'<animate attributeName="r" values="8;66;66" keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></circle>')
    near = riders[0]
    art += (f'<path d="M{ox} {oy}L{near[0]} {near[1]}" stroke="{EMBER}" stroke-width="3" stroke-linecap="round" stroke-dasharray="60">'
            f'<animate attributeName="stroke-dashoffset" values="60;60;0;0" keyTimes="0;.4;.55;1" dur="4s" repeatCount="indefinite"/></path>')
    for i, (cx, cy) in enumerate(riders):
        art += f'<circle cx="{cx}" cy="{cy}" r="7" fill="{EMBER if i == 0 else COLD}"/>'
    art += f'<rect x="{ox - 10}" y="{oy - 10}" width="20" height="20" rx="5" fill="{HOT}"/>'
    stats = [("0", "double assignments", "in 300 orders over 2 min"), ("0.11 s", "median time to", "the first rider offer"),
             ("1,000/s", "rider pings handled,", "95% in under 3 ms")]
    cols = "".join(f'<text x="{24 + i * 186}" y="126" class="n">{n}</text><text x="{24 + i * 186}" y="147" class="s">{a}</text>'
                   f'<text x="{24 + i * 186}" y="164" class="s">{b}</text>' for i, (n, a, b) in enumerate(stats))
    save("tomato.svg", 840, 216,
         f'<rect width="840" height="216" rx="14" fill="{PANEL}"/>{art}<text x="24" y="44" class="t">Tomato Live</text>'
         f'<text x="24" y="69" class="d">Food delivery dispatch, live tracking and AI support answers, running in public</text>{cols}'
         f'<text x="24" y="196" class="k">Java 27 · Spring Boot 4 · PostgreSQL 19 · Docker</text>',
         "Tomato Live: food delivery dispatch, live tracking and AI support answers. No double assignments in 300 orders "
         "over 2 minutes, 0.11 s median time to the first rider offer, 1,000 rider pings per second. Java 27, Spring Boot 4, PostgreSQL 19.")


def cards():
    bars = "".join(f'<rect x="{318 + i * 12}" y="{150 - h}" width="8" height="{h}" rx="2" fill="{EMBER if i == 0 else COLD}"/>'
                   for i, h in enumerate([62, 48, 40, 30, 22, 14]))
    card("ranker.svg", "right", "candidate-ranker", "Ranks 100,000 candidates for one job", "< 0.2 s", "on a CPU; the LLM runs beforehand",
         "Python · Polars · vLLM", bars,
         "candidate-ranker: ranks 100,000 candidates for one job in under 0.2 s on a CPU. Python, Polars, vLLM.")
    seats = "".join(f'<rect x="{318 + c * 14}" y="{90 + r * 15}" width="10" height="10" rx="2.5" fill="{HOT if (r, c) == (2, 3) else COLD}"/>'
                    for r in range(4) for c in range(5))
    card("ticketledger.svg", "left", "TicketLedger", "Cinema booking and payments", "1 seat, 1 sale", "even when payment arrives late",
         "Java 25 · Spring Boot 4 · Stripe", seats,
         "TicketLedger: cinema booking and payments. One seat is sold once, even when payment arrives late. Java 25, Spring Boot 4, Stripe.")
    ring = (f'<circle cx="353" cy="118" r="28" fill="none" stroke="{COLD}" stroke-width="7"/>'
            f'<circle cx="353" cy="118" r="28" fill="none" stroke="{EMBER}" stroke-width="7" stroke-linecap="round" stroke-dasharray="34 142">'
            f'<animateTransform attributeName="transform" type="rotate" from="0 353 118" to="360 353 118" dur="3s" repeatCount="indefinite"/></circle>')
    card("axiom.svg", "left", "Axiom", "Redis-compatible server, one event loop", "81K GET/s", "50 clients, 99% within 2.1 ms",
         "Java 24 · NIO · RESP", ring,
         "Axiom: a Redis-compatible server on one event loop. 81 thousand GET per second with 50 clients. Java 24, NIO.")
    levels = "".join(f'<rect x="{353 - w / 2}" y="{88 + i * 17}" width="{w}" height="11" rx="3" fill="{c}"/>'
                     for i, (w, c) in enumerate([(24, HOT), (40, EMBER), (56, "#38a8db"), (72, COLD)]))
    card("stratadb.svg", "right", "StrataDB", "Storage engine, in progress", "13.2M writes/s", "lock-free MemTable, 4 threads",
         "C++26 · CMake · ThreadSanitizer", levels,
         "StrataDB: a storage engine in progress. 13.2 million writes per second in the lock-free MemTable on 4 threads. C++26.")


def portfolio():
    art = (f'<rect x="654" y="26" width="150" height="104" rx="10" fill="none" stroke="{COLD}" stroke-width="3"/>'
           f'<path d="M654 48h150" stroke="{COLD}" stroke-width="3"/><circle cx="667" cy="37" r="3.5" fill="{HOT}"/>'
           f'<circle cx="679" cy="37" r="3.5" fill="{EMBER}"/><path d="M729 58l28 16v28l-28 16l-28-16v-28z" fill="{COLD}"/>'
           f'<path d="M729 90l28-16v28l-28 16z" fill="#174a69"/><path d="M729 58l28 16l-28 16l-28-16z" fill="{EMBER}"/>')
    save("portfolio.svg", 840, 156,
         f'<rect width="840" height="156" rx="14" fill="{PANEL}"/>{art}<text x="24" y="46" class="t">ankitkr.dev</text>'
         f'<text x="24" y="72" class="d">My site, built end to end: interface, 3D scene, API and database</text>'
         f'<text x="24" y="126" class="k">Next.js 16 · React 19 · TypeScript · Three.js · PostgreSQL</text>',
         "ankitkr.dev: my site, built end to end, from interface and 3D scene to API and database. Next.js 16, React 19, TypeScript, Three.js, PostgreSQL.")


def stack():
    groups = [("Backend", ["Java", "Spring Boot", "REST", "WebSocket", "SSE", "JWT"]),
              ("Frontend", ["TypeScript", "React", "Next.js", "Tailwind CSS", "Three.js"]),
              ("Data", ["PostgreSQL", "SQL", "Redis", "Flyway", "Polars"]),
              ("AI", ["Python", "Gemini API", "RAG", "vLLM", "Output validation"]),
              ("Tooling", ["Docker", "Linux", "AWS", "Azure", "Testcontainers", "k6"])]
    body, y = "", 24
    for title, items in groups:
        body += f'<text x="24" y="{y + 20}" class="g">{title}</text>'
        x = 124
        for item in items:
            w = round(len(item) * 7.7 + 26)
            body += (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="#1a2942"/>'
                     f'<text x="{x + w / 2}" y="{y + 20}" class="c" text-anchor="middle">{item}</text>')
            x += w + 8
        y += 40
    save("stack.svg", 840, y + 14, f'<rect width="840" height="{y + 14}" rx="14" fill="{PANEL}"/>{body}',
         "; ".join(f"{t}: {', '.join(i)}" for t, i in groups),
         f'.g{{font:600 14px {SANS};fill:{ICE}}}.c{{font:14px {SANS};fill:{TEXT}}}')


def buttons():
    for name in ("Portfolio", "LinkedIn", "Medium", "Email"):
        w = round(len(name) * 8.6 + 40)
        save(f"link-{name.lower()}.svg", w, 36,
             f'<rect x=".75" y=".75" width="{w - 1.5}" height="34.5" rx="9" fill="{PANEL}" stroke="{COLD}" stroke-width="1.5"/>'
             f'<text x="{w / 2}" y="23" class="b" text-anchor="middle">{name}</text>', name, f'.b{{font:600 14.5px {SANS};fill:{ICE}}}')


if __name__ == "__main__":
    header(), tomato(), cards(), portfolio(), stack(), buttons()
