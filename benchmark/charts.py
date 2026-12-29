"""Draw the README charts from results/summary.json as one HTML page of cards.

    python3 benchmark/charts.py > docs/images/src/benchmark.html

Then render the page with the blackarc-graphics skill's scripts/render.py.
"""

import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parent / "results/summary.json").read_text())
V2, V3, INK, MUTED, LINE = "#002550", "#0073FE", "#0B1220", "#54585C", "#E9EAEB"
MONO, BODY = "JetBrains Mono", "Inter"
CSS = f"""<style>
.bm{{width:1200px;height:auto;background:#fff;padding:44px 52px 36px;box-sizing:border-box;border:0}}
.bm h2{{font:500 34px 'Space Grotesk';color:{INK};margin:0 0 8px}}
.bm p{{font:400 18px {BODY};color:{MUTED};margin:0 0 18px;line-height:1.45}}
.bm .key{{font:500 17px {BODY};color:{INK};display:flex;gap:28px;margin-bottom:10px}}
.bm .key i{{display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:9px}}
.bm svg{{display:block}}
</style>"""
LABEL = {"simple-agent-2": "Lean Adapt Agent", "simple-agent-3": "Lean Scope Agent"}
KEY = (f'<div class="key"><span><i style="background:{V2}"></i>Lean Adapt Agent, all 40 skills listed'
       f'</span><span><i style="background:{V3}"></i>Lean Scope Agent, Jev picks</span></div>')


def text(x, y, words, size=16, color=INK, anchor="start", font=BODY, weight=400):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{words}</text>')


def bar(x, y, width, height, color):
    r = 4
    return (f'<path d="M{x} {y}H{x + width - r}q{r} 0 {r} {r}V{y + height - r}q0 {r} -{r} {r}H{x}Z" '
            f'fill="{color}"/>')


def panel(x, y, title, measure, show):
    """One measure: fresh tasks and one long chat, version 2 over version 3."""
    top = max(DATA[m][measure][v] for m in ("fresh", "chat") for v in ("v2", "v3"))
    out = [text(x, y, title, 20, weight=600)]
    for i, (mode, label) in enumerate((("fresh", "Fresh task"), ("chat", "Long chat"))):
        row, d = y + 24 + i * 78, DATA[mode][measure]
        out.append(text(x, row + 33, label, 16, MUTED))
        out.append(f'<path d="M{x + 98} {row - 2}V{row + 58}" stroke="{LINE}" stroke-width="2"/>')
        for j, (version, color) in enumerate((("v2", V2), ("v3", V3))):
            width = d[version] / top * 235
            out.append(bar(x + 100, row + j * 29, width, 26, color))
            out.append(text(x + 110 + width, row + j * 29 + 19, show(d[version]), 16, font=MONO))
        if d["low"] > 0 or d["high"] < 0:
            note = f'{d["change"]:+.0%}'
        else:
            note = "no clear change"
        out.append(text(x + 520, row + 34, note, 16, INK, "end", MONO if "%" in note else BODY, 600))
    return "".join(out)


def totals():
    body = (panel(0, 24, "Tokens in the first request", "first_window", lambda v: f"{v:,.0f}")
            + panel(576, 24, "Input tokens for the whole task", "tokens_in", lambda v: f"{v:,.0f}")
            + panel(0, 244, "Cost per task", "cost_usd", lambda v: f"${v:.4f}")
            + panel(576, 244, "Seconds per task", "seconds", lambda v: f"{v:.2f}"))
    return (f'<div class="card bm" id="benchmark"><h2>Smaller requests, lower cost, same '
            f'answers.</h2><p>Mean per task, 72 matched runs per agent in each mode. '
            f'Lower is better in all four.</p>{KEY}'
            f'<svg width="1096" height="430" viewBox="0 0 1096 430">{body}</svg></div>')


def growth(names, card, title):
    """First request against library size, for the agents named."""
    rows = DATA["scale"]
    left, right, top, bottom, high = 80, 860, 20, 340, 15000

    def at(size, v):
        return left + size / 240 * (right - left), bottom - v / high * (bottom - top)

    out = []
    for tick in (0, 5000, 10000, 15000):
        y = at(0, tick)[1]
        out.append(f'<path d="M{left} {y}H{right}" stroke="{LINE}"/>')
        out.append(text(left - 12, y + 5, f"{tick:,}", 15, MUTED, "end", MONO))
    for row in rows:
        out.append(text(at(row["skills"], 0)[0], bottom + 28, str(row["skills"]), 15, MUTED,
                        "middle", MONO))
    out.append(text((left + right) / 2, bottom + 58, "Skills in the library", 16, MUTED, "middle"))
    for name in names:
        color = V3 if name == "simple-agent-3" else V2
        points = [at(r["skills"], r[f"{name}_first_window"]) for r in rows]
        out.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" '
                   f'fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>')
        out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="#fff" '
                f'stroke-width="2"/>' for x, y in points]
        x, y = points[-1]
        out.append(text(x + 40, y - 2, LABEL[name], 18, weight=600))
        out.append(text(x + 40, y + 22, f"{rows[-1][name + '_first_window']:,.0f} tokens", 16,
                        MUTED, font=MONO))
    return (f'<div class="card bm" id="{card}"><h2>{title}</h2><p>Mean input tokens in the first request of a task, six tasks at each '
            f'library size.</p><svg width="1096" height="410" viewBox="0 0 1096 410">'
            f'{"".join(out)}</svg></div>')


print(CSS, totals(),
      growth(("simple-agent-2", "simple-agent-3"), "benchmark-growth",
             "The bigger the library, the more picking saves."),
      growth(("simple-agent-3",), "request-size",
             "The library grows. The request stays about the same."), sep="\n")
