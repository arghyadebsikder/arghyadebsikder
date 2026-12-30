# Notes for Claude

GitHub profile page of Arghya Deb Sikder. It looks like his portfolio, arghya.online: a sheet drawn by a pen plotter.

- `README.md` the page. Real text stays text; only the pictures below are images.
- `tools/build.py` draws the still pictures into `art/`. Edit the words there, then run `python tools/build.py` and commit `art/`.
- `tools/plotter.py` is the plotter in the hero. The pen follows the portrait's real rows; `DRAW` is how many seconds it takes.
- `tools/solving.py` draws the charts with live Codeforces and VJudge numbers. `snapshot.json` is used when a site does not answer.
- `tools/pen.py` colours, paper and lettering. `glyphs.json` holds the letters (Anek, SIL Open Font License) as outlines; `drawings.json` the line art. Both come from the `portfolio` repo.
- `.github/workflows/snake.yml` runs daily and on every push: snake and charts go to the `output` branch.

Rules: facts come from the portfolio's `content/portfolio.json`. No green. Pen two (red) only for what is live. Every picture has a light and a dark version; the big ones also a narrow one for phones. The snake stays last.
In `README.md`, keep every `<picture>` inside a `<p>` block with no blank lines in it, or GitHub breaks it apart.
