"""Build the bundled data, the flat tables and SOURCES.md from data/places/*.json and data/fx.json.

    python3 tools/build.py          write every generated file
    python3 tools/build.py --check  validate the records and fail if a generated file is out of date

By Taza (https://taza.ae). Code MIT.
"""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ["dubai", "london", "singapore", "riyadh", "abu_dhabi", "lisbon", "madrid", "paris", "new_york"]
SLOTS = ["transfer_tax", "foreign_buyer_surcharge", "registration_fees", "foreign_ownership_rule",
         "annual_property_tax", "rent_tax_nonresident", "withholding_on_rent", "sale_tax_seller",
         "gains_tax_nonresident", "withholding_on_sale", "owner_running_charges", "other_owner_taxes"]
REC_FIELDS = ["id", "slot", "title", "value", "unit", "applies_to", "payer", "effective_from",
              "effective_to", "sources", "kind", "checked", "quote"]
SRC_FIELDS = ["title", "publisher", "url", "checked", "check"]
STAGES = {"buy", "year", "sell", "gain", "withheld_sale", "withheld_rent"}
CALCS = {"rate", "fixed", "progressive", "slab", "band_fixed"}


def load():
    fx = json.load(open(os.path.join(ROOT, "data", "fx.json"), encoding="utf-8"))
    places = []
    for pid in ORDER:
        path = os.path.join(ROOT, "data", "places", pid + ".json")
        if os.path.exists(path):
            places.append(json.load(open(path, encoding="utf-8")))
    return {"about": "Taza, buying-in-dubai-compared. Records CC BY 4.0. Reference information, not tax or legal advice.",
            "version": "1.0.0", "fx": fx, "places": places}


def validate(data):
    errors = []
    for p in data["places"]:
        pid = p["place"]
        if p["currency"] not in data["fx"]["rates"]:
            errors.append(f"{pid}: no exchange rate for {p['currency']}")
        ids = set()
        for r in p["records"]:
            for f in REC_FIELDS:
                if f not in r:
                    errors.append(f"{r.get('id')}: missing {f}")
            if not r["id"].startswith(pid + "."):
                errors.append(f"{r['id']}: id must start with {pid}.")
            if r.get("slot") not in SLOTS:
                errors.append(f"{r['id']}: unknown slot {r.get('slot')}")
            if r["id"] in ids:
                errors.append(f"{r['id']}: duplicate")
            ids.add(r["id"])
            for s in r.get("sources", []):
                if s["id"] not in p["sources"]:
                    errors.append(f"{r['id']}: unknown source {s['id']}")
            if not (r.get("quote") or "").strip():
                errors.append(f"{r['id']}: empty quote")
        filled = {r["slot"] for r in p["records"]}
        gaps = {g["slot"] for g in p.get("gaps", [])}
        for slot in SLOTS:
            if slot not in filled and slot not in gaps:
                errors.append(f"{pid}: slot {slot} is neither a record nor a gap")
        for sid, s in p["sources"].items():
            for f in SRC_FIELDS:
                if f not in s:
                    errors.append(f"{pid} source {sid}: missing {f}")
        for t in p.get("model", {}).get("terms", []):
            if t["stage"] not in STAGES:
                errors.append(f"{pid} {t['id']}: bad stage")
            if t["calc"]["type"] not in CALCS:
                errors.append(f"{pid} {t['id']}: bad calc")
            if t.get("record") and t["record"] not in ids:
                errors.append(f"{pid} {t['id']}: unknown record {t['record']}")
            if t["stage"] == "year" and t.get("base") not in ("price", "rent", "net_rent", "none"):
                errors.append(f"{pid} {t['id']}: bad base")
        if "model" not in p:
            errors.append(f"{pid}: no model")
    return errors


def fmt_value(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def records_csv(data):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["place", "id", "slot", "title", "value", "unit", "formula", "payer", "effective_from",
                "effective_to", "checked", "kind", "evidence", "source_ids", "source_urls", "quote", "note"])
    for p in data["places"]:
        for r in p["records"]:
            w.writerow([p["place"], r["id"], r["slot"], r["title"], fmt_value(r["value"]), r["unit"],
                        r.get("formula") or "", r.get("payer") or "", r.get("effective_from") or "",
                        r.get("effective_to") or "", r["checked"], r["kind"], r.get("evidence", "stated"),
                        " ".join(s["id"] for s in r["sources"]),
                        " ".join(p["sources"][s["id"]]["url"] for s in r["sources"]),
                        r["quote"], r.get("note") or ""])
    return out.getvalue()


def gaps_csv(data):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["place", "slot", "why"])
    for p in data["places"]:
        for g in p.get("gaps", []):
            w.writerow([p["place"], g["slot"], g["why"]])
    return out.getvalue()


def sources_csv(data):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["place", "source_id", "title", "publisher", "url", "doc_date", "language", "checked", "archive"])
    for p in data["places"]:
        for sid, s in p["sources"].items():
            w.writerow([p["place"], sid, s["title"], s["publisher"], s["url"], s.get("doc_date") or "",
                        s.get("language") or "", s["checked"], s.get("archive") or ""])
    for sid, s in data["fx"]["sources"].items():
        w.writerow(["fx", sid, s["title"], s["publisher"], s["url"], s.get("doc_date") or "",
                    s.get("language") or "", s["checked"], s.get("archive") or ""])
    return out.getvalue()


def sources_md(data):
    lines = ["# Sources", "",
             "Every official page behind the records, by place. `checked` is the date the page was read; the figures",
             "were read a second time on that date. Generated by `tools/build.py` from `data/places/*.json`.", ""]
    for p in data["places"]:
        lines += [f"## {p['name']}", ""]
        for sid, s in p["sources"].items():
            arch = f" · [archived copy]({s['archive']})" if s.get("archive") else ""
            lines.append(f"- `{sid}`: [{s['title']}]({s['url']}), {s['publisher']}. Checked {s['checked']}.{arch}")
        lines.append("")
    lines += ["## Exchange rates", ""]
    for sid, s in data["fx"]["sources"].items():
        lines.append(f"- `{sid}`: [{s['title']}]({s['url']}), {s['publisher']}. Checked {s['checked']}.")
    return "\n".join(lines) + "\n"


def example_csv(data):
    sys.path.insert(0, os.path.join(ROOT, "python"))
    import importlib
    import buying_in_dubai_compared as m
    importlib.reload(m)
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["place", "currency", "price_local", "buy_usd", "hold_5y_usd", "sell_usd", "total_usd",
                "total_share_of_price", "total_is_lower_bound", "with_building_charges_usd", "not_found_in_official_sources", "not_computed_without_tax_value"])
    for pid in m.places():
        r = m.scenario(pid)
        c = m.scenario(pid, include_charges=True)
        w.writerow([pid, r["currency"], r["price"], r["totals_usd"]["buy"], r["totals_usd"]["hold"],
                    r["totals_usd"]["sell"], r["totals_usd"]["all"], r["share_of_price"],
                    "true" if (r["incomplete"] or r["not_computed"]) else "false",
                    c["totals_usd"]["all"] if c["totals_usd"]["all"] != r["totals_usd"]["all"] else "",
                    " ".join(r["incomplete"]), " ".join(n["term"] for n in r["not_computed"])])
    return out.getvalue()


SLOT_NAMES = {
    "transfer_tax": "Transfer tax or fee on the purchase", "foreign_buyer_surcharge": "Extra charge for a foreign buyer",
    "registration_fees": "Registration and other purchase fees", "foreign_ownership_rule": "Where a foreigner may own",
    "annual_property_tax": "Yearly property tax", "rent_tax_nonresident": "Tax on rent for a non-resident",
    "withholding_on_rent": "Tax withheld from rent", "sale_tax_seller": "Tax or fee on the sale",
    "gains_tax_nonresident": "Tax on the gain for a non-resident", "withholding_on_sale": "Tax withheld on the sale",
    "owner_running_charges": "Building charges paid by the owner", "other_owner_taxes": "Other owner taxes and fees",
}


def gaps_md(data):
    lines = ["# Gaps", "",
             "What we looked for and did not find in an official source we could read, place by place. An empty cell",
             "stays empty: nothing here is filled from memory or from another site. Gaps in the purchase, yearly, rent,",
             "sale or gains taxes mark that place's total as incomplete (`*`). The same list is in",
             "[`data/gaps.csv`](data/gaps.csv); the pages tried are in `data/places/<place>.json` under `gaps[].tried`.", ""]
    for p in data["places"]:
        gaps = p.get("gaps", [])
        if not gaps:
            continue
        lines += [f"## {p['name']}", ""]
        for g in gaps:
            lines.append(f"- **{SLOT_NAMES.get(g['slot'], g['slot'])}** (`{g['slot']}`): {g['why']}")
        lines.append("")
    lines += ["If you know an official page that settles one of these, please open an issue with its link.", ""]
    return "\n".join(lines)


def method_md(data):
    """Fill the generated part of METHOD.md: each place's options and assumptions, from the model."""
    path = os.path.join(ROOT, "METHOD.md")
    text = open(path, encoding="utf-8").read()
    a, b = "<!-- assumptions:start -->", "<!-- assumptions:end -->"
    parts = []
    for p in data["places"]:
        m = p["model"]
        items = [t["assumption"] for t in m["terms"] if t.get("assumption")]
        for name, o in (m.get("options") or {}).items():
            items.append(f"Option `{name}` (default {o['default']}): {o['about']}.")
        if not items:
            continue
        parts.append(f"**{p['name']}**\n")
        parts += [f"- {x}" for x in items]
        parts.append("")
    head, rest = text.split(a, 1)
    tail = rest.split(b, 1)[1]
    return head + a + "\n" + "\n".join(parts) + b + tail


def outputs(data):
    blob = json.dumps(data, ensure_ascii=False, indent=1)
    js = ("// Generated by tools/build.py from data/places/*.json. Do not edit.\n"
          "// Taza (https://taza.ae), buying-in-dubai-compared. Records CC BY 4.0.\n"
          "export default " + blob + ";\n")
    return {
        "python/buying_in_dubai_compared/places.json": blob + "\n",
        "js/data.js": js,
        "docs/data.js": js,
        "docs/calc.js": open(os.path.join(ROOT, "js", "index.js"), encoding="utf-8").read(),
        "data/records.csv": records_csv(data),
        "data/gaps.csv": gaps_csv(data),
        "data/sources.csv": sources_csv(data),
        "SOURCES.md": sources_md(data),
        "GAPS.md": gaps_md(data),
        "METHOD.md": method_md(data),
    }


def main():
    check = "--check" in sys.argv
    data = load()
    errors = validate(data)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    stale = []
    files = outputs(data)
    for rel, text in files.items():
        path = os.path.join(ROOT, rel)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != text:
            if check:
                stale.append(rel)
            else:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "w", encoding="utf-8").write(text)
    # the example table needs the fresh bundle, so it comes last
    rel = "data/example-usd-1m.csv"
    text = example_csv(data)
    path = os.path.join(ROOT, rel)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        if check:
            stale.append(rel)
        else:
            open(path, "w", encoding="utf-8").write(text)
    if stale:
        print("out of date, run tools/build.py:", ", ".join(stale))
        sys.exit(1)
    n = sum(len(p["records"]) for p in data["places"])
    print(f"ok: {len(data['places'])} places, {n} records")


if __name__ == "__main__":
    main()
