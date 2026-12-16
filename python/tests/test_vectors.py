import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "python"))
import buying_in_dubai_compared as m  # noqa: E402

V = json.load(open(os.path.join(ROOT, "tests", "vectors.json"), encoding="utf-8"))


class Vectors(unittest.TestCase):
    def test_calc(self):
        for c in V["calc"]:
            self.assertAlmostEqual(m.apply_calc(c["calc"], c["base"]), c["expect"], places=6)

    def test_scenarios(self):
        for c in V["scenarios"]:
            r = m.scenario(c["place"], **c["options"])
            with self.subTest(place=c["place"], options=c["options"]):
                self.assertEqual(r["totals"], c["totals"])
                self.assertEqual(r["totals_usd"], c["totals_usd"])
                self.assertEqual({l["term"]: l["amount"] for l in r["lines"]}, c["lines"])
                self.assertEqual({w["term"]: w["amount"] for w in r["withheld"]}, c["withheld"])

    def test_hand_checked(self):
        for c in V["hand_checked"]:
            r = m.scenario(c["place"], **c["options"])
            if "total_local" in c:
                self.assertAlmostEqual(r["totals"]["all"], c["total_local"], places=2)
            got = {l["term"]: l["amount"] for l in r["lines"]}
            for term, amount in c.get("lines", {}).items():
                self.assertAlmostEqual(got[term], amount, places=2)

    def test_every_line_has_a_record(self):
        for pid in m.places():
            for l in m.scenario(pid, include_charges=True)["lines"]:
                rec = m.record(l["record"])
                self.assertTrue(rec["sources"], l["record"])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            m.scenario("dubai", price_usd=0)
        with self.assertRaises(ValueError):
            m.scenario("dubai", no_such_option=1)
        with self.assertRaises(KeyError):
            m.scenario("atlantis")


if __name__ == "__main__":
    unittest.main()
