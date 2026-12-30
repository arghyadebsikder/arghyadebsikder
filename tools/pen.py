"""Paper, inks and lettering shared by build.py and solving.py. Standard library only."""
import json
from pathlib import Path

HERE = Path(__file__).parent
GLYPHS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

# The colours of arghya.online (src/styles/tokens.css in the portfolio repo)
INKS = {
    "light": dict(bg="#F8F3E7", grid="#E9E1CD", sheet="#FFFDF8", ink="#14204F", p1="#1F35B5",
                  p2="#C2311F", graphite="#565E7E", on_p1="#FFFDF8"),
    "dark": dict(bg="#13205A", grid="#213076", sheet="#1B2A6B", ink="#FBF6E9", p1="#FBEBC8",
                 p2="#FF9B83", graphite="#BAC3E6", on_p1="#13205A"),
}
TRACK = {"head": -0.012, "bold": 0, "body": 0}


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _advances(text, style):
    g, x = GLYPHS[style], 0
    for i, c in enumerate(text):
        yield c, x
        x += g["adv"][c] + g["kern"].get(text[i:i + 2], 0) + TRACK[style] * 1000
    yield None, x


def measure(text, style, size):
    return list(_advances(text, style))[-1][1] * size / 1000


def wrap(text, style, size, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and measure(trial, style, size) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def balance(text, style, size, width):
    """The narrowest width that needs no extra line, so a title never leaves one word alone."""
    count = len(wrap(text, style, size, width))
    while count > 1 and len(wrap(text, style, size, width - 4)) == count and measure(max(text.split(), key=len), style, size) < width - 4:
        width -= 4
    return width


class Page:
    """One SVG drawing. Letters are outlines, because GitHub does not load web fonts inside pictures."""

    def __init__(self, w, h, theme, title):
        self.w, self.h, self.c, self.title = w, h, INKS[theme], title
        self.body, self.defs, self.used, self.css = [], [], set(), ""

    def add(self, s):
        self.body.append(s)

    def paper(self):
        c = self.c
        self.defs.append(f'<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">'
                         f'<path d="M.5 32V.5H32" fill="none" stroke="{c["grid"]}"/></pattern>')
        self.add(f'<path fill="{c["bg"]}" d="M0 0h{self.w}v{self.h}H0z"/><path fill="url(#grid)" d="M0 0h{self.w}v{self.h}H0z"/>')

    def sheet(self, x, y, w, h):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{self.c["sheet"]}" stroke="{self.c["ink"]}" stroke-width="1.5"/>')

    def text(self, s, x, y, size, style="body", ink="ink", anchor="start"):
        if anchor != "start":
            x -= measure(s, style, size) * (1 if anchor == "end" else 0.5)
        out = []
        for ch, at in _advances(s, style):
            if ch and ch != " ":
                gid = f"{style}{ord(ch)}"
                self.used.add((gid, style, ch))
                out.append(f'<use href="#{gid}" x="{n(at)}"/>')
        k = size / 1000
        self.add(f'<g fill="{self.c.get(ink, ink)}" transform="translate({n(x)} {n(y)}) scale({k:g})">{"".join(out)}</g>')

    def lines(self, s, x, y, size, width, leading=1.4, **kw):
        for line in wrap(s, kw.get("style", "body"), size, width):
            self.text(line, x, y, size, **kw)
            y += size * leading
        return y

    def bangla(self, x, y, size):
        self.add(f'<path fill="{self.c["ink"]}" transform="translate({n(x)} {n(y)}) scale({size / 1000:g})" d="{GLYPHS["nameBangla"]["d"]}"/>')

    def save(self, path):
        glyphs = "".join(f'<path id="{g}" d="{GLYPHS[s]["d"][ch]}"/>' for g, s, ch in sorted(self.used))
        css = f"<style>{self.css}</style>" if self.css else ""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
            f'<title>{self.title}</title>{css}<defs>{"".join(self.defs)}{glyphs}</defs>{"".join(self.body)}</svg>\n', encoding="utf-8")
