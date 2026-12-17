"""What a foreign buyer pays to buy, hold, rent out and sell a home in Dubai and eight other places.

By Taza (https://taza.ae). Data CC BY 4.0, code MIT. Reference information, not tax or legal advice.

Every figure comes from the bundled ``places.json``, built from the repository's ``data/places/`` folder.
Each line of a result names the record it rests on; each record names its official source and the date
it was checked. The JavaScript library in ``js/`` gives the same answers on the same test cases.
"""
import json
import math
import os

__version__ = "1.0.1"

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "places.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

# Slots that change the total: a gap in one of these makes a place's total incomplete.
COUNTED = ("transfer_tax", "foreign_buyer_surcharge", "registration_fees", "annual_property_tax",
           "rent_tax_nonresident", "sale_tax_seller", "gains_tax_nonresident")

DEFAULTS = {
    "price_usd": 1_000_000,
    "years": 5,
    "gross_yield": 0.05,
    "growth": 0.03,
    "include_charges": False,
    "agent_buy": 0.0,
    "agent_sell": 0.0,
    "tax_value_share": None,
}


def money(x):
    """Round half away from zero to 2 decimals, the same way as the JavaScript library."""
    s = -1 if x < 0 else 1
    return s * math.floor(abs(x) * 100 + 0.5 + 1e-9) / 100


def places():
    """Ids of the places, in the order of the comparison."""
    return [p["place"] for p in DATA["places"]]


def place(place_id):
    for p in DATA["places"]:
        if p["place"] == place_id:
            return p
    raise KeyError(f"unknown place {place_id!r}; known: {', '.join(places())}")


def record(record_id):
    """The record behind a line: value, unit, effective dates, sources, quote."""
    pid = record_id.split(".", 1)[0]
    for r in place(pid)["records"]:
        if r["id"] == record_id:
            return r
    raise KeyError(record_id)


def source(place_id, source_id):
    return place(place_id)["sources"][source_id]


def fx(currency):
    """Local currency per US dollar, as dated in data/fx.json."""
    return DATA["fx"]["rates"][currency]["per_usd"]


def apply_calc(calc, base):
    t = calc["type"]
    if t == "rate":
        return base * calc["rate"]
    if t == "fixed":
        return calc["amount"]
    if t == "band_fixed":
        # bands: [[upper limit or None, amount]]: a fixed amount for the band the base falls in
        for upto, amount in calc["bands"]:
            if upto is None or base <= upto:
                return amount
        raise ValueError("band table has no open top band")
    if t == "progressive":
        # bands: [[upper limit or None, rate], ...], marginal: each rate on the slice up to its limit
        tax, lower = 0.0, 0.0
        for upto, rate in calc["bands"]:
            top = base if upto is None else min(base, upto)
            if top > lower:
                tax += (top - lower) * rate
            if upto is None or base <= upto:
                break
            lower = upto
        return tax
    if t == "slab":
        # bands: [[upper limit or None, rate, amount to deduct]]: the rate of the slab the base falls in
        # applies to the whole base, less the deduction (Portugal's IMT table works this way)
        for upto, rate, deduct in calc["bands"]:
            if upto is None or base <= upto:
                return max(0.0, base * rate - deduct)
        raise ValueError("slab table has no open top band")
    raise ValueError(f"unknown calc type {t!r}")


def _base_share(term, opts):
    bs = term.get("base_share")
    if not bs:
        return 1.0
    return bs["value"] if "value" in bs else opts.get(bs["option"], bs.get("default"))


def _share(term, opts):
    sh = term.get("share")
    if not sh:
        return 1.0
    v = opts.get(sh["option"], sh["default"])
    if not 0 <= v <= 1:
        raise ValueError(f"{sh['option']} must be between 0 and 1")
    return 1 - v if sh.get("complement") else v


def option_names(place_id):
    """Options of one place: the common ones plus any option its terms name."""
    p = place(place_id)
    names = set(DEFAULTS) | set(p["model"].get("options", {}))
    names |= {t["share"]["option"] for t in p["model"]["terms"] if t.get("share")}
    return names


def scenario(place_id, **options):
    """Buy a home worth ``price_usd``, let it for ``years`` at ``gross_yield`` of the price a year,
    sell it after the price grew by ``growth`` a year. Returns every line in local currency and US dollars.

    Options (all optional): price_usd, years, gross_yield, growth, include_charges (owner's building charges,
    only where a figure exists), agent_buy and agent_sell (shares of the price; 0 by default because they
    are market prices, not rules), tax_value_share (the official tax value of the home as a share of its
    price, where a tax is set on such a value; None by default, which leaves those taxes out and lists them
    under not_computed), plus any option a term of the place names (for example
    dubai_buyer_share, the buyer's part of Dubai's 4% fee, 0.5 by the law's default).
    """
    p = place(place_id)
    opts = dict(DEFAULTS)
    for k, v in p["model"].get("options", {}).items():
        opts.setdefault(k, v["default"])
    unknown = set(options) - option_names(place_id)
    if unknown:
        raise ValueError(f"unknown option(s) for {place_id}: {', '.join(sorted(unknown))}")
    opts.update(options)
    if opts["price_usd"] <= 0 or opts["years"] < 1:
        raise ValueError("price_usd must be positive and years at least 1")

    rate = fx(p["currency"])
    price = opts["price_usd"] * rate
    years = int(opts["years"])
    rent = price * opts["gross_yield"]
    sale_price = price * (1 + opts["growth"]) ** years

    lines, flags, not_computed = [], [], []

    def skip(term):
        if term.get("base_share") and _base_share(term, opts) is None:
            not_computed.append({"term": term["id"], "record": term.get("record"), "label": term["label"],
                                 "needs": term["base_share"]["option"]})
            return True
        return False

    def add(term, stage, amount, per_year=False):
        lines.append({
            "term": term["id"], "record": term.get("record"), "label": term["label"], "stage": stage,
            "group": term.get("group", "tax"), "per_year": money(amount) if per_year else None,
            "amount": money(amount * years) if per_year else money(amount),
        })
        if term.get("assumption"):
            flags.append({"term": term["id"], "text": term["assumption"]})

    terms = p["model"]["terms"]
    # 1. buying
    buy_total = 0.0
    for t in terms:
        if t["stage"] != "buy":
            continue
        if skip(t):
            continue
        a = apply_calc(t["calc"], price * _base_share(t, opts)) * _share(t, opts)
        add(t, "buy", a)
        buy_total += a
    if opts["agent_buy"]:
        a = price * opts["agent_buy"]
        lines.append({"term": "agent_buy", "record": None, "label": "Agent's fee on buying (reader's figure)",
                      "stage": "buy", "group": "market", "per_year": None, "amount": money(a)})
        buy_total += a

    # 2. holding, one year at a time (rent and taxes do not change from year to year in this model)
    hold_year, deductible = 0.0, 0.0
    for t in terms:
        if t["stage"] != "year":
            continue
        if t.get("group") == "charge" and not opts["include_charges"]:
            continue
        if skip(t):
            continue
        base = {"price": price, "rent": rent, "net_rent": max(0.0, rent - deductible), "none": 0.0}[t["base"]]
        base *= _base_share(t, opts)
        a = apply_calc(t["calc"], base) * _share(t, opts)
        add(t, "hold", a, per_year=True)
        hold_year += a
        if t.get("deductible"):
            deductible += a
    hold_total = hold_year * years

    # 3. selling
    sell_total = 0.0
    for t in terms:
        if t["stage"] != "sell":
            continue
        if skip(t):
            continue
        a = apply_calc(t["calc"], sale_price * _base_share(t, opts)) * _share(t, opts)
        add(t, "sell", a)
        sell_total += a
    if opts["agent_sell"]:
        a = sale_price * opts["agent_sell"]
        lines.append({"term": "agent_sell", "record": None, "label": "Agent's fee on selling (reader's figure)",
                      "stage": "sell", "group": "market", "per_year": None, "amount": money(a)})
        sell_total += a

    # 4. tax on the gain: sale price less purchase price and the costs of buying and selling
    gain = max(0.0, sale_price - price - buy_total - sell_total)
    gain_total = 0.0
    for t in terms:
        if t["stage"] != "gain":
            continue
        if skip(t):
            continue
        a = apply_calc(t["calc"], gain * _base_share(t, opts)) * _share(t, opts)
        add(t, "sell", a)
        gain_total += a

    # 5. amounts withheld on account (paid early, then set against the tax; not an extra cost)
    withheld = []
    for t in terms:
        if t["stage"] in ("withheld_sale", "withheld_rent"):
            base = sale_price if t["stage"] == "withheld_sale" else rent * years
            withheld.append({"term": t["id"], "record": t.get("record"), "label": t["label"],
                             "amount": money(apply_calc(t["calc"], base))})

    total = buy_total + hold_total + sell_total + gain_total
    usd = lambda x: money(x / rate)
    return {
        "place": place_id, "name": p["name"], "currency": p["currency"], "fx_per_usd": rate,
        "options": opts,
        "price": money(price), "sale_price": money(sale_price), "rent_per_year": money(rent),
        "gain_before_tax": money(gain),
        "lines": lines, "withheld": withheld, "flags": flags, "not_computed": not_computed,
        "gaps": [g["slot"] for g in p.get("gaps", [])],
        "incomplete": [g["slot"] for g in p.get("gaps", []) if g["slot"] in COUNTED],
        "totals": {
            "buy": money(buy_total), "hold": money(hold_total), "sell": money(sell_total + gain_total),
            "all": money(total),
        },
        "totals_usd": {
            "buy": usd(buy_total), "hold": usd(hold_total), "sell": usd(sell_total + gain_total),
            "all": usd(total),
        },
        "share_of_price": round(total / price, 6),
        "share_of_rent": round(total / (rent * years), 6) if rent else None,
    }


def compare(**options):
    """The same scenario for every place, cheapest first by total in US dollars.
    Options a place does not use (for example dubai_buyer_share elsewhere) are passed only where they apply."""
    rows = [scenario(pid, **{k: v for k, v in options.items() if k in option_names(pid)}) for pid in places()]
    return sorted(rows, key=lambda r: r["totals_usd"]["all"])
