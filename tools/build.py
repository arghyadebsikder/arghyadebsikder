"""Draws the still pictures of the profile into art/. Run: python tools/build.py"""
import json
from plotter import machine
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


def hero(theme, narrow):
    w, h = (440, 852) if narrow else (880, 450)
    pg = Page(w, h, theme, "Arghya Deb Sikder")
    pg.paper()
    x = 26 if narrow else 40
    size = (388 if narrow else 448) / measure("Deb Sikder", "head", 1)
    y = (30 if narrow else 54) + size * .7
    pg.text("Arghya", x, y, size, "head")
    pg.text("Deb Sikder", x, y + size * .9, size, "head")
    y += size * .9 + (56 if narrow else 66)
    pg.bangla(x, y, 29 if narrow else 31)
    pg.lines(TAGLINE, x, y + 42, 21, 388 if narrow else 430)
    machine(pg, theme, DRAWINGS[f"portrait-{theme}"], *((27.5, 374, 1.1) if narrow else (512, 15)))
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
