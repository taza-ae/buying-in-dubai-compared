"""Draw the charts of this repository from the data, with the library itself.

    python3 figures/build_charts.py

Writes two plain SVG figures for encyclopaedias and newsrooms (figures/, CC BY 4.0, no branding) and the README
chart in a light and a dark version (img/). Every number comes from compare() with the default example: a home worth
USD 1 million, bought, let for five years at 5% gross and sold at 3% growth a year. Code MIT.
"""
import os
import sys
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))
import buying_in_dubai_compared as lib  # noqa: E402

ROWS = lib.compare()
STAGES = ("buy", "hold", "sell")
NAMES = {"buy": "Buying", "hold": "Five years of letting", "sell": "Selling"}


def pct(x):
    return f"{x * 100:.1f}%"


def write(path, svg):
    path = os.path.join(ROOT, path)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != svg:  # write only on change: the folder may sync to a cloud drive
        open(path, "w", encoding="utf-8").write(svg)
    print("ok", os.path.relpath(path, ROOT))


BUY_SLOTS = ("transfer_tax", "foreign_buyer_surcharge", "registration_fees")


def low_total(r):
    return bool(r["incomplete"] or r["not_computed"])


def low_buy(r):
    return any(s in BUY_SLOTS for s in r["incomplete"])


def bars(title, sub, rows, values, colours, theme, highlight=None, legend=None, notes=(), low=low_total):
    """Horizontal bars, one row per place, stacked by the keys in colours."""
    W, left, right, top, rowh = 860, 150, 90, 92 if legend else 70, 34
    H = top + rowh * len(rows) + 30 + 18 * len(notes) + 10
    top_val = max(sum(values(r).values()) for r in rows)
    step = 0.1 if top_val > 0.3 else 0.05
    scale_max = step * (int(top_val / step) + 1)
    sx = (W - left - right) / scale_max
    t = theme
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="{escape(title)}">',
         f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
         f'<text x="20" y="30" font-size="19" font-weight="bold" fill="{t["ink"]}">{escape(title)}</text>',
         f'<text x="20" y="52" font-size="13" fill="{t["muted"]}">{escape(sub)}</text>']
    if legend:
        x = 20
        for k in colours:
            o.append(f'<rect x="{x}" y="64" width="12" height="12" rx="2" fill="{colours[k]}"/>')
            o.append(f'<text x="{x + 18}" y="75" font-size="13" fill="{t["ink"]}">{escape(legend[k])}</text>')
            x += 34 + 6.4 * len(legend[k])
    # grid
    g = 0.0
    while g <= scale_max + 1e-9:
        gx = left + g * sx
        o.append(f'<line x1="{gx:.1f}" y1="{top - 6}" x2="{gx:.1f}" y2="{top + rowh * len(rows)}" '
                 f'stroke="{t["grid"]}" stroke-width="1"/>')
        o.append(f'<text x="{gx:.1f}" y="{top + rowh * len(rows) + 18}" font-size="12" text-anchor="middle" '
                 f'fill="{t["muted"]}">{int(round(g * 100))}%</text>')
        g += step
    for i, r in enumerate(rows):
        y = top + i * rowh
        bold = highlight and r["place"] == highlight
        o.append(f'<text x="{left - 10}" y="{y + rowh / 2 + 5}" font-size="14" text-anchor="end" '
                 f'fill="{t["ink"]}"{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}>'
                 f'{escape(r["name"] + (" *" if low(r) else ""))}</text>')
        x = left
        v = values(r)
        for k, c in colours.items():
            w = v.get(k, 0) * sx
            if w > 0:
                fill = t["dubai"] if (bold and len(colours) == 1) else c
                o.append(f'<rect x="{x:.1f}" y="{y + 7}" width="{w:.1f}" height="{rowh - 14}" fill="{fill}"/>')
            x += w
        o.append(f'<text x="{x + 6:.1f}" y="{y + rowh / 2 + 5}" font-size="13" fill="{t["ink"]}"'
                 f'{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}>'
                 f'{"at least " if low(r) else ""}{pct(sum(v.values()))}</text>')
    ny = top + rowh * len(rows) + 40
    for n in notes:
        o.append(f'<text x="20" y="{ny}" font-size="12" fill="{t["muted"]}">{escape(n)}</text>')
        ny += 18
    o.append("</svg>\n")
    return "\n".join(o)


def stage_shares(r):
    return {k: r["totals"][k] / r["price"] for k in STAGES}


NEUTRAL = {"bg": "#ffffff", "ink": "#222222", "muted": "#555555", "grid": "#dddddd", "dubai": "#0072b2"}
NEUTRAL_STAGES = {"buy": "#0072b2", "hold": "#56b4e9", "sell": "#e69f00"}
LIGHT = {"bg": "#ffffff", "ink": "#0f2a3d", "muted": "#4d6475", "grid": "#e3eaef", "dubai": "#f47230"}
DARK = {"bg": "#0d1117", "ink": "#e6edf3", "muted": "#9aa7b2", "grid": "#2a3440", "dubai": "#ff8a4c"}
LIGHT_STAGES = {"buy": "#257de0", "hold": "#12a594", "sell": "#f2a600"}
DARK_STAGES = {"buy": "#4c9bff", "hold": "#2cc7b2", "sell": "#ffc233"}

EXAMPLE = "Home worth USD 1 million, let 5 years at 5% gross rent, sold after 5 years at 3% growth a year"
NOTES = ("Taxes and government fees for a foreign non-resident individual. No agents, no mortgage, no building charges.",
         "* Incomplete total, so a lower bound: a figure not found in an official source, or a yearly tax that needs an official tax value.")


def main():
    rows = ROWS
    write("figures/Taxes_and_fees_on_a_home_Dubai_and_eight_places.svg", bars(
        "Taxes and fees on a home over five years, share of the price", EXAMPLE, rows, stage_shares,
        NEUTRAL_STAGES, NEUTRAL, legend=NAMES, notes=NOTES))
    buy_rows = sorted(rows, key=lambda r: r["totals"]["buy"] / r["price"])
    write("figures/Taxes_and_fees_when_buying_a_home_Dubai_and_eight_places.svg", bars(
        "Taxes and fees when buying a home, share of the price",
        "Home worth USD 1 million bought by a foreign non-resident individual, no agent, no mortgage",
        buy_rows, lambda r: {"buy": r["totals"]["buy"] / r["price"]}, {"buy": NEUTRAL_STAGES["buy"]}, NEUTRAL,
        notes=("Dubai and Abu Dhabi: the transfer fee split half and half, the legal default; the contract may say otherwise.",
               "Riyadh: the 5% transfer tax is on the seller by default.",
               "* Incomplete, so a lower bound: a purchase fee not found in an official source."), low=low_buy))
    for name, theme, cols in (("light", LIGHT, LIGHT_STAGES), ("dark", DARK, DARK_STAGES)):
        write(f"img/chart-total-{name}.svg", bars(
            "What a foreign buyer pays to buy, let and sell a home", EXAMPLE, rows, stage_shares, cols, theme,
            highlight="dubai", legend=NAMES, notes=NOTES))


if __name__ == "__main__":
    main()
