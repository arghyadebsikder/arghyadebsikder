"""Draws the still pictures of the profile into art/. Run: python tools/build.py"""
import json
from pen import HERE, INKS, Page, balance, measure, n, wrap

ART = HERE.parent / "art"
DRAWINGS = json.loads((HERE / "drawings.json").read_text(encoding="utf-8"))
TAGLINE = "Solving problems with mathematics, code, intelligent engineering and AI."
PROJECTS = [
    ("pen-plotter", "plotter", "2D Pen Plotter",
     "A robot that writes and draws on paper for me, because I would rather build a machine than copy out an assignment by hand.",
     "Built with Arduino"),
    ("smart-locker", "lock", "Smart Attendance and Locker System",
     "A library locker that opens with a student ID card or a phone, without a barcode queue or a key to carry.",
     "Built with NFC and a mobile app"),
    ("anti-deforestation", "tree", "Anti-Deforestation System",
     "EnviroSense guards a tree. It raises the alarm when someone cuts it, a storm brings it down, or there is fire nearby.",
     "Built with ESP32, Arduino, LoRa radio and sensors"),
]
BUTTONS = [("work", "See the work", True), ("resume", "See my résumé", False), ("write", "Write to me", False)]


def portrait(pg, theme, x, y, h):
    """The line portrait, plotted once by a bridge and pen like the one on the 2D Pen Plotter."""
    w, c = h * 1152 / 1344, pg.c
    if theme == "light":
        art = f'<svg x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" viewBox="0 0 1152 1344"><path d="{DRAWINGS["portrait-light"]}" fill="none" stroke="{c["p1"]}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"/></svg>'
    else:
        art = f'<svg x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" viewBox="0 0 2304 2688"><path d="{DRAWINGS["portrait-dark"]}" fill="{c["p1"]}"/></svg>'
    pg.defs.append(f'<clipPath id="drawn"><rect class="drawn" x="{n(x - 4)}" y="{n(y)}" width="{n(w + 8)}" height="{n(h)}"/></clipPath>')
    pg.add(f'<g clip-path="url(#drawn)">{art}</g>')
    # The bridge waits above the page, so a still picture shows only the finished portrait.
    away = -(y + 70)
    pg.add(f'<g class="bridge" style="transform:translateY({n(away)}px)"><g transform="translate({n(x)} {n(y)})" fill="{c["sheet"]}" stroke="{c["ink"]}" stroke-width="2" stroke-linejoin="round">'
           f'<path d="M-14-34h{n(w + 28)}v10H-14z"/><path d="M-20-42h12v26h-12zM{n(w + 8)}-42h12v26h-12z"/>'
           f'<g class="pen"><path d="M-15-46h30v32h-30z"/><path d="M-5-14v7l5 9 5-9v-7z" fill="{c["p2"]}" stroke="{c["p2"]}"/></g></g></g>')
    pg.css += (
        f"@keyframes drawn{{from{{transform:scaleY(0)}}}}"
        f"@keyframes bridge{{0%{{transform:translateY({n(away)}px)}}8%{{transform:translateY(0)}}86%{{transform:translateY({n(h)}px)}}100%{{transform:translateY({n(away)}px)}}}}"
        f"@keyframes pen{{from{{transform:translateX({n(w * .06)}px)}}to{{transform:translateX({n(w * .94)}px)}}}}"
        f".drawn{{transform-origin:0 {n(y)}px}}.pen{{transform:translateX({n(w / 2)}px)}}"
        "@media (prefers-reduced-motion:no-preference){"
        ".drawn{animation:drawn 5.46s .56s linear both}.bridge{animation:bridge 7s linear both}"
        ".pen{animation:pen .39s ease-in-out 18 alternate}}")


def hero(theme, narrow):
    w, h = (440, 700) if narrow else (880, 430)
    pg = Page(w, h, theme, "Arghya Deb Sikder")
    pg.paper()
    x = 26 if narrow else 40
    size = (388 if narrow else 448) / measure("Deb Sikder", "head", 1)
    y = (30 if narrow else 44) + size * .7
    pg.text("Arghya", x, y, size, "head")
    pg.text("Deb Sikder", x, y + size * .9, size, "head")
    y += size * .9 + (56 if narrow else 66)
    pg.bangla(x, y, 29 if narrow else 31)
    pg.lines(TAGLINE, x, y + 42, 21, 388 if narrow else 430)
    if narrow:
        portrait(pg, theme, 220 - 143, 356, 334)
    else:
        portrait(pg, theme, 532, 32, 372)
    return pg


def work(theme, narrow, key, title, summary, tools):
    c = INKS[theme]
    if narrow:
        w, tx, tw, ts, ss = 440, 26, 388, 37, 20
    else:
        w, tx, tw, ts, ss = 880, 384, 462, 40, 21
    hw = balance(title, "head", ts, tw)
    head = wrap(title, "head", ts, hw)
    body = wrap(summary, "body", ss, tw)
    block = ts * len(head) + 12 + ss * 1.4 * len(body) + 34
    h = round(22 + 253 + 22 + block + 22) if narrow else 270
    pg = Page(w, h, theme, title)
    pg.sheet(1, 1, w - 2, h - 2)
    dx, dy, dw = (26, 18, 388) if narrow else (30, 28, 322)
    dh = dw * 310 / 480
    if not narrow:
        dy = (h - dh) / 2
    art = DRAWINGS[key].replace("var(--sheet)", c["sheet"]).replace('class="pen2"', f'stroke="{c["p2"]}"')
    pg.add(f'<svg x="{dx}" y="{n(dy)}" width="{dw}" height="{n(dh)}" viewBox="30 40 480 310" fill="none" stroke="{c["p1"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{art}</svg>')
    y = (dy + dh + 22 if narrow else (h - block) / 2) + ts * .78
    y = pg.lines(title, tx, y, ts, hw, leading=1, style="head")
    y = pg.lines(summary, tx, y + 4, ss, tw)
    pg.text(tools, tx, y + 8, 18, ink="graphite")
    return pg


def button(theme, label, solid):
    w = round(measure(label, "bold", 17) + 40)
    pg = Page(w, 46, theme, label)
    c = pg.c
    fill, stroke = (c["p1"], c["p1"]) if solid else ("none", c["ink"])
    pg.add(f'<rect x="1" y="1" width="{w - 2}" height="44" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.75"/>')
    pg.text(label, w / 2, 29, 17, "bold", "on_p1" if solid else "ink", "middle")
    return pg


if __name__ == "__main__":
    for theme in INKS:
        for narrow in (False, True):
            end = f'{"-narrow" if narrow else ""}-{theme}.svg'
            hero(theme, narrow).save(ART / f"hero{end}")
            for name, *rest in PROJECTS:
                work(theme, narrow, *rest).save(ART / f"{name}{end}")
        for name, label, solid in BUTTONS:
            button(theme, label, solid).save(ART / f"button-{name}-{theme}.svg")
