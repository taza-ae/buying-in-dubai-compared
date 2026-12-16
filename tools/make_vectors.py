"""Write tests/vectors.json: scenarios whose totals both libraries must reproduce.

Run it only after a deliberate change to the records; then read the diff of tests/vectors.json line by line.
Cases marked hand_checked were worked out by hand from the records before they were added. Code MIT.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))
import buying_in_dubai_compared as m

HAND = json.load(open(os.path.join(ROOT, "tests", "hand_checked.json")))
OPTION_SETS = [
    {},
    {"include_charges": True},
    {"price_usd": 400000, "growth": 0.0},
    {"price_usd": 2500000, "gross_yield": 0.04, "growth": 0.05, "years": 10},
    {"gross_yield": 0.07, "growth": -0.02, "agent_buy": 0.02, "agent_sell": 0.02},
    {"tax_value_share": 0.6, "include_charges": True},
]
cases = []
for pid in m.places():
    for o in OPTION_SETS:
        r = m.scenario(pid, **o)
        cases.append({"place": pid, "options": o, "totals": r["totals"], "totals_usd": r["totals_usd"],
                      "lines": {l["term"]: l["amount"] for l in r["lines"]},
                      "withheld": {w["term"]: w["amount"] for w in r["withheld"]}})
for pid, o in [("dubai", {"dubai_buyer_share": 1.0}), ("abu_dhabi", {"abu_dhabi_buyer_share": 1.0}),
               ("riyadh", {"riyadh_buyer_share": 0.5}), ("paris", {"paris_rental_value_share": 0.4})]:
    r = m.scenario(pid, **o)
    cases.append({"place": pid, "options": o, "totals": r["totals"], "totals_usd": r["totals_usd"],
                  "lines": {l["term"]: l["amount"] for l in r["lines"]},
                  "withheld": {w["term"]: w["amount"] for w in r["withheld"]}})
calc = [
    {"calc": {"type": "progressive", "bands": [[125000, 0.02], [250000, 0.04], [None, 0.07]]}, "base": 300000, "expect": 11000.0},
    {"calc": {"type": "slab", "bands": [[100000, 0.01, 0], [None, 0.06, 5000]]}, "base": 200000, "expect": 7000.0},
    {"calc": {"type": "band_fixed", "bands": [[500000, 150], [None, 500]]}, "base": 500000, "expect": 150},
    {"calc": {"type": "rate", "rate": 0.04}, "base": 3672500, "expect": 146900.0},
]
json.dump({"about": "Shared test cases for python/ and js/. Amounts in local currency except totals_usd.",
           "hand_checked": HAND, "calc": calc, "scenarios": cases},
          open(os.path.join(ROOT, "tests", "vectors.json"), "w"), indent=1)
print(len(cases), "scenarios")
