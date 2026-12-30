"""The pen plotter in the hero. Its pen follows the real rows of the line portrait, there and back, one after another."""
import re
from pen import n

W, H = 350, 420              # the machine's own measurements
PX, PY, PW = 44, 84, 262     # where the portrait lies on the paper
PH = PW * 1344 / 1152
BAR = -34                    # the bridge runs this far above the tip of the pen
STEP = PW * 14 / 1152        # from one pass of the pen to the next
HOME = (62, 58)              # where the pen waits
DRAW, GAP = 15.0, 0.03       # seconds for all rows, and between two rows


def rows(path, unit):
    """Left end, right end and height of every pass of the pen, read from the portrait's own lines."""
    found = []
    for part in re.findall(r"M[^M]+", path):
        x, y, rest = re.match(r"M(-?[\d.]+)[ ,]?(-?[\d.]+)(.*)", part, re.S).groups()
        nums = [float(v) for v in re.findall(r"-?\d*\.?\d+", rest)]
        xs, ys = [float(x)], [float(y)]
        for dx, dy in zip(nums[::2], nums[1::2]):
            xs.append(xs[-1] + dx)
            ys.append(ys[-1] + dy)
        found.append((min(xs), max(xs), sum(ys) / len(ys)))
    top, passes = min(y for *_, y in found), {}
    for a, b, y in found:
        k = round((y - top) * unit / STEP)
        a0, b0 = passes.get(k, (a, b))
        passes[k] = (min(a, a0), max(b, b0))
    return [(PX + a * unit, PX + b * unit, PY + top * unit + k * STEP) for k, (a, b) in sorted(passes.items())]


def motion(lines):
    """Keyframes for the carriage, the bridge, the pulley and the ink that has reached the paper."""
    start, down, up, back = 0.9, 0.15, 0.2, 1.3
    speed = sum(b - a for a, b, _ in lines) / (DRAW - GAP * len(lines))
    total = start + down + DRAW + up + back
    x_, y_, band, done, spin = [], [], [], [], []
    pct = lambda t: f"{t / total * 100:.3f}".rstrip("0").rstrip(".") + "%"

    def at(t, x=None, y=None, ease=""):
        if x is not None:
            x_.append(f"{pct(t)}{{transform:translateX({n(x)}px){ease}}}")
            spin.append(f"{pct(t)}{{transform:rotate({round(x / 8 * 57.3)}deg){ease}}}")
        if y is not None:
            y_.append(f"{pct(t)}{{transform:translateY({n(y)}px){ease}}}")

    ease = ";animation-timing-function:ease-in-out"
    at(0, *HOME, ease)
    t = start
    at(t, lines[0][0], lines[0][2])
    t += down
    band.append(f"0%{{transform:translate({-W}px,{n(lines[0][2])}px)}}")
    done.append("0%{transform:scaleY(0)}")
    for i, (a, b, y) in enumerate(lines):
        x0, x1 = (a, b) if i % 2 == 0 else (b, a)
        shift = -W if i % 2 == 0 else 0          # the wet end of the band is always under the pen
        reached = (y - STEP / 2 - PY) / PH
        at(t, x0, y)
        band.append(f"{pct(t)}{{transform:translate({n(x0 + shift)}px,{n(y)}px)}}")
        done.append(f"{pct(t)}{{transform:scaleY({max(reached, 0):.4f})}}")
        t += (b - a) / speed
        at(t, x1, y)
        band.append(f"{pct(t)}{{transform:translate({n(x1 + shift)}px,{n(y)}px)}}")
        done.append(f"{pct(t)}{{transform:scaleY({max(reached, 0):.4f})}}")
        t += GAP
    end = start + down + DRAW
    done.append(f"{pct(end)},100%{{transform:scaleY(1)}}")
    at(end + up, x1, y, ease)
    at(total, *HOME)
    lift = (f"0%,{pct(start)}{{transform:translateY(-5px)}}{pct(start + down)},{pct(end)}{{transform:none}}"
            f"{pct(end + up)},100%{{transform:translateY(-5px)}}")
    css = "".join(f"@keyframes {k}{{{''.join(v)}}}" for k, v in
                  (("px", x_), ("py", y_), ("band", band), ("done", done), ("spin", spin)))
    css += (f"@keyframes lift{{{lift}}}.done{{transform-origin:0 {PY}px}}"
            f".px{{transform:translateX({HOME[0]}px)}}.py{{transform:translateY({HOME[1]}px)}}.lift{{transform:translateY(-5px)}}"
            "@media (prefers-reduced-motion:no-preference){"
            + "".join(f".{k}{{animation:{k} {total:g}s linear both}}" for k in ("px", "py", "band", "done", "spin", "lift")) + "}")
    return css


def machine(pg, theme, drawing, x, y, scale=1):
    c, dark = pg.c, theme == "dark"
    unit = PW / (2304 if dark else 1152)
    css = motion(rows(drawing, unit))
    pg.css += css
    ink = f'stroke="{c["ink"]}" stroke-width="1.5" stroke-linejoin="round"'
    metal, shade = ("#2C3C85", "#0B1440") if dark else ("#E4E6F1", "#14204F")
    paint = f'fill="{c["p1"]}"' if dark else f'fill="none" stroke="{c["p1"]}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"'
    screw = lambda sx, sy, r=1.6: f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{c["ink"]}"/>'
    teeth = f'stroke="{c["ink"]}" stroke-width="3" stroke-dasharray="2 3"'
    pg.defs.append(
        f'<clipPath id="inked"><rect class="done" x="0" y="{PY}" width="{W}" height="{n(PH)}"/>'
        f'<rect class="band" x="0" y="{n(-STEP / 2 - .3)}" width="{W}" height="{n(STEP + .6)}"/></clipPath>'
        f'<clipPath id="rails"><path d="M8 14h12v392H8zM330 14h12v392h-12z"/></clipPath>'
        f'<clipPath id="bar"><path d="M28 {BAR - 9}h296v18H28z"/></clipPath>')
    out = [
        # bed: frame, rails and the sheet of paper held by its corners
        f'<path d="M8 404h334v12H8zM8 4h334v10H8z" fill="{metal}" {ink}/>',
        f'<path d="M34 72h282v330H34z" fill="{c["sheet"]}" {ink}/>',
        f'<path d="M34 86V72h14zM302 72h14v14zM34 388v14h14zM316 388v14h-14z" fill="{c["p1"]}"/>',
        f'<path d="M8 4h12v412H8zM330 4h12v412h-12z" fill="{metal}" {ink}/>',
        f'<g clip-path="url(#rails)"><g class="py"><path d="M14-440V440M336-440V440" {teeth}/></g></g>',
        f'<path d="M2 398h24v20H2zM324 398h24v20h-24z" fill="{c["sheet"]}" {ink}/>',
        "".join(screw(a, b) for a in (7, 21, 329, 343) for b in (403, 413)),
        f'<g clip-path="url(#inked)"><g transform="translate({PX} {PY}) scale({unit:.5f})"><path d="{drawing}" {paint}/></g></g>',
        # bridge
        f'<g class="py"><path d="M22 {BAR}h308v18H22z" fill="{shade}" opacity="{.45 if dark else .13}"/>',
        f'<path d="M14 {BAR - 9}h322v18H14z" fill="{metal}" {ink}/><path d="M14 {BAR - 4}h322M14 {BAR + 4}h322" stroke="{c["ink"]}" stroke-width=".9"/>',
        f'<g clip-path="url(#bar)"><g class="px"><path d="M-350 {BAR}H350" {teeth}/></g></g>',
        # stepper motor on the left, idler on the right
        f'<rect x="0" y="{BAR - 15}" width="30" height="30" rx="3" fill="{c["sheet"]}" {ink}/>',
        "".join(screw(a, BAR + b) for a in (5, 25) for b in (-10, 10)),
        f'<g transform="translate(15 {BAR})"><circle r="9" fill="{metal}" {ink}/><g class="spin"><path d="M0-8V8M-8 0H8" {ink}/></g><circle r="2.5" fill="{c["ink"]}"/></g>',
        f'<rect x="323" y="{BAR - 13}" width="26" height="26" rx="3" fill="{c["sheet"]}" {ink}/>',
        f'<g transform="translate(336 {BAR})"><circle r="7.5" fill="{metal}" {ink}/><g class="spin"><path d="M0-6.5V6.5M-6.5 0H6.5" {ink}/></g><circle r="2" fill="{c["ink"]}"/></g>',
        # carriage with its wheels, servo and pen
        f'<g class="px"><path d="M-12 {BAR - 12}h38v40h-38z" fill="{shade}" opacity="{.45 if dark else .13}"/>',
        f'<rect x="-19" y="{BAR - 19}" width="38" height="38" rx="3" fill="{c["sheet"]}" {ink}/>',
        "".join(f'<circle cx="{a}" cy="{BAR + b}" r="4" fill="{metal}" {ink}/>{screw(a, BAR + b, 1.2)}' for a in (-13, 13) for b in (-13, 13)),
        f'<circle cx="13" cy="{BAR}" r="2.2" fill="{c["p2"]}"/>',
        f'<g class="lift"><path d="M-5-8V-60a5 5 0 0 1 10 0V-8L1.2-1.5h-2.4z" fill="{c["p1"]}" {ink}/><path d="M-5-10H5M-5-52H5" {ink}/><path d="M-1.4-2.5h2.8L0 1.5z" fill="{c["ink"]}"/></g>',
        f'<path d="M-9 {BAR - 5}h18v14H-9z" fill="{metal}" {ink}/>{screw(-6, BAR + 2, 1.3)}{screw(6, BAR + 2, 1.3)}</g></g>',
    ]
    pg.add(f'<g transform="translate({n(x)} {n(y)}) scale({scale:g})">{"".join(out)}</g>')
