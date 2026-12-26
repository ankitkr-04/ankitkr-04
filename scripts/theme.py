"""Palette, typeface and helpers shared by every image in the profile. Standard library only.

The README is one poster cut into tiles. Above ground is the city of commits; below it, each section is a
deeper layer. Tiles touch, so every tile paints its own background to the edge.
"""
import base64
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
PHONE = "(max-width: 767px)"
FULL, HALF, QUARTER = (840, 420), (420, 210), (210, 105)   # desktop and phone drawing widths

SKY = ["#ffdca6", "#ffad75", "#f3695c", "#b93b67"]
SUN = "#fff3cf"
GROUND = ["#3b1237", "#300f31", "#250c2a", "#1b0921", "#120617"]
SURFACE, GRID = "#6b2551", "#7d2f5b"
HEAT = ["#8c3560", "#c1455f", "#f0715a", "#ffb46c"]
INK, CREAM, SOFT, AMBER, CORAL = "#3b1237", "#fff1df", "#d3aebd", "#ffb46c", "#ff7f61"

WIDTHS = {int(k): v for k, v in json.loads((HERE / "widths.json").read_text(encoding="utf-8")).items()}
FONT = (HERE / "font.woff2").read_bytes()
esc = html.escape


def measure(value, size, weight=400):
    table = WIDTHS[weight]
    return sum(table.get(ch, .6) for ch in value) * size


def fit(value, size, weight, width):
    if measure(value, size, weight) <= width:
        return value
    while value and measure(value + "…", size, weight) > width:
        value = value[:-1]
    return value.rstrip(" ,.:;-(") + "…"


def wrap(value, size, weight, width):
    lines, line = [], ""
    for word in value.split():
        trial = f"{line} {word}".strip()
        if line and measure(trial, size, weight) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def text(x, y, value, size, color, weight=400, anchor="", extra=""):
    end = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" font-weight="{weight}" fill="{color}"{end}{extra}>{esc(value)}</text>'


def rect(x, y, w, h, fill, r=0, extra=""):
    if x == y == r == 0:  # a tile background: bleed past the edge so no seam shows between tiles
        x, y, w, h = -4, -4, w + 8, h + 8
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}"{extra}/>'


def arrow(x, y, color, size=9):
    return (f'<path d="M{x:g} {y:g}l{size}-{size}m-{size * .8:g} 0h{size * .8:g}v{size * .8:g}" fill="none" stroke="{color}" '
            f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>')


def wave(width, y, depth, fill, bottom, phase=0):
    """The uneven edge where one layer of ground meets the next."""
    step = width / 4
    path = f"M-4 {y}H0"
    for i in range(4):
        lift = depth if (i + phase) % 2 else -depth
        path += f"q{step / 2:g} {lift:g} {step:g} 0"
    return f'<path fill="{fill}" d="{path}h4V{bottom + 4}H-4z"/>'


def font_for(body):
    """Embed only the letters used when fontTools is installed; otherwise embed the whole (18 KB) font."""
    try:
        import io
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return FONT
    options = subset.Options()
    options.flavor, options.layout_features, options.hinting = "woff2", ["kern", "tnum"], False
    font = TTFont(io.BytesIO(FONT), recalcTimestamp=False)
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=html.unescape(body))
    subsetter.subset(font)
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def draw(name, label, painter, sizes=FULL, css="", live=False):
    """painter(width, phone) returns (height, svg). Live tiles always embed the same font so reruns match."""
    for width, suffix in zip(sizes, ("", "-phone")):
        height, body = painter(width, bool(suffix))
        font = base64.b64encode(FONT if live else font_for(body)).decode()
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
               f'viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{esc(label)}"><style>'
               f'@font-face{{font-family:P;src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:400 700}}'
               f'text{{font-family:P,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}{css}'
               f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n')
        path = ASSETS / f"{name}{suffix}.svg"
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            path.write_text(svg, encoding="utf-8")


def tile(name, label, share="100%", url=""):
    """README markup for one tile. No spaces inside, so tiles that share a row stay on it."""
    inner = (f'<picture><source media="{PHONE}" srcset="assets/{name}-phone.svg">'
             f'<img src="assets/{name}.svg" width="{share}" align="top" alt="{esc(label)}"></picture>')
    return f'<a href="{esc(url)}">{inner}</a>' if url else inner
