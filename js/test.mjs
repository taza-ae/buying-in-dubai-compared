import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { scenario, applyCalc, places, record, compare } from "./index.js";

const V = JSON.parse(readFileSync(new URL("../tests/vectors.json", import.meta.url), "utf8"));
const near = (a, b, d = 0.005) => assert.ok(Math.abs(a - b) <= d, `${a} != ${b}`);

test("calc types", () => { for (const c of V.calc) near(applyCalc(c.calc, c.base), c.expect, 1e-6); });

test("shared scenarios", () => {
  for (const c of V.scenarios) {
    const r = scenario(c.place, c.options);
    assert.deepEqual(r.totals, c.totals, `${c.place} ${JSON.stringify(c.options)}`);
    assert.deepEqual(r.totals_usd, c.totals_usd);
    assert.deepEqual(Object.fromEntries(r.lines.map((l) => [l.term, l.amount])), c.lines);
    assert.deepEqual(Object.fromEntries(r.withheld.map((w) => [w.term, w.amount])), c.withheld);
  }
});

test("hand-checked cases", () => {
  for (const c of V.hand_checked) {
    const r = scenario(c.place, c.options);
    if ("total_local" in c) near(r.totals.all, c.total_local);
    const got = Object.fromEntries(r.lines.map((l) => [l.term, l.amount]));
    for (const [k, v] of Object.entries(c.lines || {})) near(got[k], v);
  }
});

test("every line has a sourced record", () => {
  for (const p of places()) for (const l of scenario(p, { include_charges: true }).lines) assert.ok(record(l.record).sources.length);
});

test("compare passes place options only where they apply", () => {
  assert.equal(compare({ dubai_buyer_share: 1 }).length, places().length);
});

test("bad input", () => {
  assert.throws(() => scenario("dubai", { price_usd: 0 }));
  assert.throws(() => scenario("dubai", { no_such_option: 1 }));
  assert.throws(() => scenario("atlantis"));
});
