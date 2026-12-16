// What a foreign buyer pays to buy, hold, rent out and sell a home in Dubai and eight other places.
// By Taza (https://taza.ae). Data CC BY 4.0, code MIT. Reference information, not tax or legal advice.
// Reads the bundled data.js, built from data/places/ by tools/build.py. Same answers as the Python library.
import DATA from "./data.js";

export { DATA };
export const version = "1.0.0";

// Slots that change the total: a gap in one of these makes a place's total incomplete.
export const COUNTED = ["transfer_tax", "foreign_buyer_surcharge", "registration_fees", "annual_property_tax",
  "rent_tax_nonresident", "sale_tax_seller", "gains_tax_nonresident"];

export const DEFAULTS = {
  price_usd: 1000000, years: 5, gross_yield: 0.05, growth: 0.03,
  include_charges: false, agent_buy: 0, agent_sell: 0, tax_value_share: null,
};

// Round half away from zero to 2 decimals, the same way as the Python library.
export function money(x) {
  const s = x < 0 ? -1 : 1;
  return (s * Math.floor(Math.abs(x) * 100 + 0.5 + 1e-9)) / 100;
}

export const places = () => DATA.places.map((p) => p.place);

export function place(id) {
  const p = DATA.places.find((q) => q.place === id);
  if (!p) throw new Error(`unknown place ${id}; known: ${places().join(", ")}`);
  return p;
}

export function record(recordId) {
  const r = place(recordId.split(".")[0]).records.find((q) => q.id === recordId);
  if (!r) throw new Error(`unknown record ${recordId}`);
  return r;
}

export const source = (placeId, sourceId) => place(placeId).sources[sourceId];
export const fx = (currency) => DATA.fx.rates[currency].per_usd;

export function applyCalc(calc, base) {
  switch (calc.type) {
    case "rate": return base * calc.rate;
    case "fixed": return calc.amount;
    case "band_fixed":
      for (const [upto, amount] of calc.bands) if (upto === null || base <= upto) return amount;
      throw new Error("band table has no open top band");
    case "progressive": {
      let tax = 0, lower = 0;
      for (const [upto, rate] of calc.bands) {
        const top = upto === null ? base : Math.min(base, upto);
        if (top > lower) tax += (top - lower) * rate;
        if (upto === null || base <= upto) break;
        lower = upto;
      }
      return tax;
    }
    case "slab":
      for (const [upto, rate, deduct] of calc.bands) {
        if (upto === null || base <= upto) return Math.max(0, base * rate - deduct);
      }
      throw new Error("slab table has no open top band");
    default: throw new Error(`unknown calc type ${calc.type}`);
  }
}

function baseShare(term, opts) {
  const bs = term.base_share;
  if (!bs) return 1;
  if ("value" in bs) return bs.value;
  return bs.option in opts ? opts[bs.option] : (bs.default ?? null);
}

function share(term, opts) {
  const sh = term.share;
  if (!sh) return 1;
  const v = sh.option in opts ? opts[sh.option] : sh.default;
  if (!(v >= 0 && v <= 1)) throw new Error(`${sh.option} must be between 0 and 1`);
  return sh.complement ? 1 - v : v;
}

// Options of one place: the common ones plus any option its terms name.
export function optionNames(placeId) {
  const p = place(placeId);
  const names = new Set(Object.keys(DEFAULTS));
  for (const k of Object.keys(p.model.options || {})) names.add(k);
  for (const t of p.model.terms) if (t.share) names.add(t.share.option);
  return names;
}

// See the Python docstring of scenario(): same options, same result shape.
export function scenario(placeId, options = {}) {
  const p = place(placeId);
  const opts = { ...DEFAULTS };
  for (const [k, v] of Object.entries(p.model.options || {})) if (!(k in opts)) opts[k] = v.default;
  const known = optionNames(placeId);
  const unknown = Object.keys(options).filter((k) => !known.has(k)).sort();
  if (unknown.length) throw new Error(`unknown option(s) for ${placeId}: ${unknown.join(", ")}`);
  Object.assign(opts, options);
  if (!(opts.price_usd > 0) || opts.years < 1) throw new Error("price_usd must be positive and years at least 1");

  const rate = fx(p.currency);
  const price = opts.price_usd * rate;
  const years = Math.trunc(opts.years);
  const rent = price * opts.gross_yield;
  const salePrice = price * (1 + opts.growth) ** years;
  const lines = [], flags = [], notComputed = [];
  const skip = (t) => {
    if (t.base_share && baseShare(t, opts) === null) {
      notComputed.push({ term: t.id, record: t.record ?? null, label: t.label, needs: t.base_share.option });
      return true;
    }
    return false;
  };
  const add = (t, stage, amount, perYear = false) => {
    lines.push({
      term: t.id, record: t.record ?? null, label: t.label, stage, group: t.group || "tax",
      per_year: perYear ? money(amount) : null, amount: perYear ? money(amount * years) : money(amount),
    });
    if (t.assumption) flags.push({ term: t.id, text: t.assumption });
  };
  const terms = p.model.terms;

  let buyTotal = 0;
  for (const t of terms) {
    if (t.stage !== "buy") continue;
    if (skip(t)) continue;
    const a = applyCalc(t.calc, price * baseShare(t, opts)) * share(t, opts);
    add(t, "buy", a); buyTotal += a;
  }
  if (opts.agent_buy) {
    const a = price * opts.agent_buy;
    lines.push({ term: "agent_buy", record: null, label: "Agent's fee on buying (reader's figure)", stage: "buy", group: "market", per_year: null, amount: money(a) });
    buyTotal += a;
  }

  let holdYear = 0, deductible = 0;
  for (const t of terms) {
    if (t.stage !== "year") continue;
    if (t.group === "charge" && !opts.include_charges) continue;
    if (skip(t)) continue;
    let base = { price, rent, net_rent: Math.max(0, rent - deductible), none: 0 }[t.base];
    base *= baseShare(t, opts);
    const a = applyCalc(t.calc, base) * share(t, opts);
    add(t, "hold", a, true); holdYear += a;
    if (t.deductible) deductible += a;
  }
  const holdTotal = holdYear * years;

  let sellTotal = 0;
  for (const t of terms) {
    if (t.stage !== "sell") continue;
    if (skip(t)) continue;
    const a = applyCalc(t.calc, salePrice * baseShare(t, opts)) * share(t, opts);
    add(t, "sell", a); sellTotal += a;
  }
  if (opts.agent_sell) {
    const a = salePrice * opts.agent_sell;
    lines.push({ term: "agent_sell", record: null, label: "Agent's fee on selling (reader's figure)", stage: "sell", group: "market", per_year: null, amount: money(a) });
    sellTotal += a;
  }

  const gain = Math.max(0, salePrice - price - buyTotal - sellTotal);
  let gainTotal = 0;
  for (const t of terms) {
    if (t.stage !== "gain") continue;
    if (skip(t)) continue;
    const a = applyCalc(t.calc, gain * baseShare(t, opts)) * share(t, opts);
    add(t, "sell", a); gainTotal += a;
  }

  const withheld = [];
  for (const t of terms) {
    if (t.stage !== "withheld_sale" && t.stage !== "withheld_rent") continue;
    const base = t.stage === "withheld_sale" ? salePrice : rent * years;
    withheld.push({ term: t.id, record: t.record ?? null, label: t.label, amount: money(applyCalc(t.calc, base)) });
  }

  const total = buyTotal + holdTotal + sellTotal + gainTotal;
  const usd = (x) => money(x / rate);
  const round6 = (x) => Math.round(x * 1e6) / 1e6;
  return {
    place: placeId, name: p.name, currency: p.currency, fx_per_usd: rate, options: opts,
    price: money(price), sale_price: money(salePrice), rent_per_year: money(rent), gain_before_tax: money(gain),
    lines, withheld, flags, not_computed: notComputed, gaps: (p.gaps || []).map((g) => g.slot),
    incomplete: (p.gaps || []).map((g) => g.slot).filter((s) => COUNTED.includes(s)),
    totals: { buy: money(buyTotal), hold: money(holdTotal), sell: money(sellTotal + gainTotal), all: money(total) },
    totals_usd: { buy: usd(buyTotal), hold: usd(holdTotal), sell: usd(sellTotal + gainTotal), all: usd(total) },
    share_of_price: round6(total / price),
    share_of_rent: rent ? round6(total / (rent * years)) : null,
  };
}

// The same scenario for every place, cheapest first by total in US dollars.
// Options a place does not use (for example dubai_buyer_share elsewhere) are passed only where they apply.
export function compare(options = {}) {
  return places()
    .map((id) => {
      const known = optionNames(id);
      return scenario(id, Object.fromEntries(Object.entries(options).filter(([k]) => known.has(k))));
    })
    .sort((a, b) => a.totals_usd.all - b.totals_usd.all);
}
