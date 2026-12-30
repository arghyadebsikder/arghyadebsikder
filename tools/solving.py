"""Draws the problem-solving charts with today's numbers. Run: python tools/solving.py dist
Runs every day in .github/workflows/snake.yml. If a site does not answer, snapshot.json is used for it."""
import json
import math
import sys
import time
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from pen import HERE, INKS, Page, n

SAVED = json.loads((HERE / "snapshot.json").read_text(encoding="utf-8"))
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "readme-charts/1.0"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)


def codeforces(handle):
    def call(path):
        time.sleep(2)  # the public API allows one request every two seconds
        body = get(f"https://codeforces.com/api/{path}")
        if body["status"] != "OK":
            raise RuntimeError(body.get("comment"))
        return body["result"]

    user = call(f"user.info?handles={handle}")[0]
    first = {}
    for s in call(f"user.status?handle={handle}"):
        if s.get("verdict") == "OK":
            p = s["problem"]
            key = f'{p.get("contestId", p.get("problemsetName"))}{p["index"]}'
            first[key] = min(first.get(key, math.inf), s["creationTimeSeconds"])
    months = {}
    for t in first.values():
        m = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m")
        months[m] = months.get(m, 0) + 1
    contests = [[datetime.fromtimestamp(r["ratingUpdateTimeSeconds"], timezone.utc).strftime("%Y-%m-%d"), r["newRating"]]
                for r in call(f"user.rating?handle={handle}")]
    return dict(handle=handle, checked=date.today().isoformat(), rating=user.get("rating"), solved=len(first),
                ids=list(first), monthly=sorted(months.items()), contests=contests)


def vjudge(handle):
    records = {k: v for k, v in get(f"https://vjudge.net/user/solveDetail/{handle}")["acRecords"].items() if v}
    if not records:
        raise RuntimeError("no solved problems in the answer")
    return dict(handle=handle, checked=date.today().isoformat(), solved=sum(map(len, records.values())),
                codeforces=[str(i) for k in ("CodeForces", "Gym") for i in records.get(k, [])])


def fresh(name, fetch):
    try:
        return fetch(SAVED[name]["handle"])
    except Exception as e:  # any failure means the same thing here: keep the saved numbers
        print(f"{name} could not be read ({e}). Using the numbers saved on {SAVED[name]['checked']}.")
        return SAVED[name]


def every_month(monthly):
    """The last 18 months, with a place for the ones without a solved problem."""
    counts, out = dict(monthly), []
    y, m = map(int, monthly[0][0].split("-"))
    today = date.today().strftime("%Y-%m")
    while (key := f"{y}-{m:02d}") <= today:
        out.append((key, counts.get(key, 0)))
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out[-18:]


def short(day):
    return f"{MONTHS[int(day[5:7]) - 1]} {day[2:4]}"


def bars(pg, x, y, w, h, monthly):
    c, data = pg.c, every_month(monthly)
    top, step = max(max(v for _, v in data), 1), w / len(data)
    pg.defs.append(f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v6" stroke="{c["p1"]}" stroke-width="2.4"/></pattern>')
    for i, (_, v) in enumerate(data):
        if v:
            bh, bx = v / top * h, x + i * step + step * .16
            pg.add(f'<rect x="{n(bx)}" y="{n(y + h - bh)}" width="{n(step * .68)}" height="{n(bh)}" fill="url(#hatch)" stroke="{c["p1"]}" stroke-width="1.5"/>')
            if v == top or i == len(data) - 1:
                pg.text(str(v), bx + step * .34, y + h - bh - 8, 16, "bold", anchor="middle")
    pg.add(f'<path d="M{n(x)} {n(y + h)}h{n(w)}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    pg.text(short(data[0][0]), x, y + h + 24, 16, ink="graphite")
    pg.text(short(data[-1][0]), x + w, y + h + 24, 16, ink="graphite", anchor="end")


def rating(pg, x, y, w, h, contests):
    c, vals = pg.c, [v for _, v in contests]
    lo, hi = math.floor((min(vals) - 60) / 200) * 200, math.ceil((max(vals) + 60) / 200) * 200
    gutter, r = 44, 14

    def px(i):
        return x + gutter + i / max(len(vals) - 1, 1) * (w - gutter - r)

    def py(v):
        return y + h - (v - lo) / (hi - lo) * h

    for v in range(lo, hi + 1, 200 if hi - lo <= 1000 else 400):
        pg.add(f'<path d="M{n(x + gutter)} {n(py(v))}h{n(w - gutter)}" stroke="{c["ink"]}" stroke-opacity=".16"/>')
        pg.text(str(v), x + gutter - 10, py(v) + 5, 15, ink="graphite", anchor="end")
    d = f"M{n(px(0))} {n(py(vals[0]))}" + "".join(f"H{n(px(i))}V{n(py(v))}" for i, v in enumerate(vals) if i)
    pg.add(f'<path d="{d}" fill="none" stroke="{c["p1"]}" stroke-width="2.25" stroke-linejoin="round"/>')
    best, last = vals.index(max(vals)), len(vals) - 1
    for i, v in enumerate(vals):
        ink = c["p2"] if i == last else c["p1"]
        pg.add(f'<circle cx="{n(px(i))}" cy="{n(py(v))}" r="4.5" fill="{ink}" stroke="{c["sheet"]}" stroke-width="1.5"/>')
        if i in (best, last):
            pg.text(str(v), px(i), py(v) - 13, 16, "bold", anchor="middle")
    pg.text(short(contests[0][0]), x + gutter, y + h + 24, 16, ink="graphite")
    pg.text(short(contests[-1][0]), x + w, y + h + 24, 16, ink="graphite", anchor="end")


def draw(theme, narrow, cf, vj):
    total = cf["solved"] + vj["solved"] - len(set(cf["ids"]) & set(vj["codeforces"]))
    w, h = (440, 850) if narrow else (880, 440)
    pg = Page(w, h, theme, f"{total} problems solved, Codeforces rating {cf['rating']}")
    pg.paper()
    m = 20 if narrow else 28
    pg.text(f"{total} problems solved", m, 62, 46, "head")
    sites = f"{cf['solved']} on Codeforces and {vj['solved']} on VJudge. "
    y = pg.lines(sites + "A problem on both counts once.", m, 94, 18, w - 2 * m, ink="graphite")
    sw, sh = (400, 330) if narrow else (404, 296)
    y0 = y - 4 if narrow else 122
    for i, (name, chart, data) in enumerate((("Solved each month on Codeforces", bars, cf["monthly"]),
                                             ("Codeforces contest rating", rating, cf["contests"]))):
        sx, sy = (m, y0 + i * (sh + 16)) if narrow else (m + i * (sw + 16), y0)
        pg.sheet(sx, sy, sw, sh)
        pg.text(name, sx + 20, sy + 34, 18, "bold")
        chart(pg, sx + 20, sy + 80, sw - 40, sh - 126, data)
    return pg


def snake_on_paper(folder):
    """Puts the ruled sheet behind the contribution snake, if it has been drawn already."""
    for theme, file in (("light", "github-snake.svg"), ("dark", "github-snake-dark.svg")):
        path = folder / file
        if not path.exists() or 'id="grid"' in (svg := path.read_text(encoding="utf-8")):
            continue
        x, y, w, h = svg.split('viewBox="', 1)[1].split('"', 1)[0].split()
        c = INKS[theme]
        paper = (f'<defs><pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M.5 32V.5H32" fill="none" stroke="{c["grid"]}"/></pattern></defs>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" style="fill:{c["bg"]}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" style="fill:url(#grid)"/>')
        path.write_text(svg.replace("</style>", "</style>" + paper, 1), encoding="utf-8")


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    cf, vj = fresh("codeforces", codeforces), fresh("vjudge", vjudge)
    for theme in INKS:
        for narrow in (False, True):
            draw(theme, narrow, cf, vj).save(out / f'solving{"-narrow" if narrow else ""}-{theme}.svg')
    snake_on_paper(out)
