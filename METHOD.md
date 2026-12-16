# Method

How the records were collected and how the libraries and the calculator turn them into amounts.

## 1. Who the buyer is

One profile for all nine places, so that the rows compare like with like:

- a **foreign individual**, not a citizen and not resident for tax in the country of the home;
- buying a **finished resale home** in the city itself (no off-plan purchase, no new-build VAT, no first-home relief);
- paying **cash**, with no mortgage;
- **letting it unfurnished** to a private tenant for the whole period, with no other income in that country;
- **selling** it at the end, to a buyer who is not connected to them.

A company buyer, a resident, a second home kept empty, a furnished or short-stay let, or a home outside the city can
pay quite different taxes. They are not covered.

## 2. The twelve questions

Every place answers the same twelve questions (`slot` in the records). Each is answered by a record or listed as a
gap in [GAPS.md](GAPS.md):

| Slot | Question |
|---|---|
| `transfer_tax` | What tax or fee is charged on the purchase price? |
| `foreign_buyer_surcharge` | Does a foreign or non-resident buyer pay more? |
| `registration_fees` | What other official fees does registering the purchase cost? |
| `foreign_ownership_rule` | Where and how may a foreigner own a home? |
| `annual_property_tax` | Is there a yearly tax on owning the home? |
| `rent_tax_nonresident` | How is the rent taxed for a non-resident owner? |
| `withholding_on_rent` | Is tax withheld from the rent? |
| `sale_tax_seller` | What tax or fee is charged to the seller on the sale? |
| `gains_tax_nonresident` | How is the gain taxed for a non-resident seller? |
| `withholding_on_sale` | Is part of the price withheld from a non-resident seller? |
| `owner_running_charges` | What building charges does the owner pay? |
| `other_owner_taxes` | Any other recurring tax or fee on the owner of a let home? |

## 3. What counts as a source

- A law, decree, regulation or the official page of the authority that sets or collects the tax or fee. Each record
  quotes a short phrase from its first source, in the source's language, with the article or section in `where`.
- Each source records its publisher, URL, document date where there is one, the date we read it, and an Internet
  Archive copy where one could be made.
- No secondary sites, no tax-guide summaries, no other comparison tables and no figures from memory. Pages behind a
  captcha, a login or a refusal (HTTP 403) were not forced; where that left a question unanswered, it is a gap.
- **Stated or read from the absence of a rule.** Most zeros are stated outright ("The UAE does not levy income tax on
  individuals."). A few rest on an official text that sets one rule for everyone, such as Dubai's fee schedule, which
  has no rate by nationality. Those records carry `"evidence": "absence"` and say so in their note.
- One figure is not official: Dubai's building service charge (`dubai.owner_running_charges`), which is Taza's own
  measure from the open service-charge register (the 1.23 points of yield it takes, across 659 buildings, in the
  [yields study](https://taza.ae/research/dubai-net-yields-2026/)). It is `"kind": "derived"` and is **off** in the
  totals unless you switch building charges on. No other place has an official figure, so their charges are gaps.
- Every source was read when its record was written, and read again before release, by
  [`tools/check_sources.py`](tools/check_sources.py) (pages and PDFs a script can read) and in a browser (two pages
  that build their text in the browser). The values themselves were also re-derived by hand from the saved text for
  each place's main lines.

## 4. From records to amounts

Each place's file has a `model`: a list of `terms`, each tied to a record, with the stage it falls in, the base it is
charged on and how it is calculated. The Python and JavaScript libraries follow the same steps:

1. `price` = `price_usd` × the exchange rate in [`data/fx.json`](data/fx.json).
2. `rent` = `price` × `gross_yield`, the same every year.
3. `sale_price` = `price` × (1 + `growth`) ^ `years`.
4. **Buying**: every `buy` term on the price, plus the buyer's agent if set.
5. **Each year**: yearly taxes on the price (with `tax_value_share` where the law uses an official tax value), on the
   rent, or on the net rent. Net rent = rent less the yearly terms marked `deductible` (property tax, and the Dubai
   service charge when it is counted). The year's amount × `years` gives the holding stage.
6. **Selling**: every `sell` term on the sale price, plus the seller's agent if set.
7. **Gain** = sale price − price − buying costs − selling costs. Gains taxes are charged on it, never on less than
   zero.
8. Amounts **withheld at source** (UK non-resident landlord scheme, US FIRPTA and 30% on rent, Spain's 3% of the price) are
   listed separately and not added: they are advances on the taxes above, credited when the owner files.
9. Every amount is rounded to cents, half away from zero, the same way in both languages.

Calculations used: `rate` (a share of the base), `fixed` (an amount), `band_fixed` (a fee looked up by band),
`progressive` (each slice of the base at its own rate) and `slab` (one rate on the whole base, set by the band it falls
in, with an optional fixed part).

**Shares.** Where the law lets buyer and seller decide who pays (Dubai and Abu Dhabi transfer fee, Riyadh's transfer
tax), a term has a `share` option: the buyer's part is counted on purchase and the rest (`complement`) on sale.
Because the comparison follows one owner who buys and later sells, both parts fall on that owner; only the timing
changes.

**Left out until you give a value.** A yearly tax charged on an official tax value (New York City, Madrid, Lisbon,
Paris) cannot be worked out from the price. Such terms are skipped and listed in `not_computed` unless you set
`tax_value_share` (or, for Paris, `paris_rental_value_share`).

**Incomplete.** A place is marked `incomplete` (and `*` in the tables) when a gap falls in a slot that changes the
total: transfer tax, foreign-buyer surcharge, registration fees, yearly property tax, tax on rent, tax on the sale or
tax on the gain. The total then counts only what was found.

## 5. Assumptions, place by place

Generated from the `assumption` fields of the models by `tools/build.py`; the calculator shows the same text.

<!-- assumptions:start -->
**Dubai**

- Dubai service charge: Taza's city figure for finished apartment buildings, not an official rate; each building's budget differs.
- Option `dubai_buyer_share` (default 0.5): buyer's part of the 4% DLD fee; 0.5 is the law's default, 1 if the contract puts it all on the buyer.

**London**

- England: the buyer owns no other home anywhere in the world; if they do, the 5% higher rates are added too.
- England: the landlord gets no personal allowance (not a British or EEA citizen, no treaty claim) and has no other UK income; letting expenses other than the building charge are not deducted.
- England: the rent already fills the basic rate band, so the whole gain is taxed at 24%; with a lower rent part of it would be at 18%.

**Singapore**

- Singapore: the buyer's nationality has no free trade agreement giving citizen treatment (US citizens, for example, are treated as citizens).
- Singapore: Annual Value is taken equal to the assumed rent; IRAS sets its own figure.
- Singapore: actual expenses are claimed (property tax, and the building charge if included); no mortgage interest.

**Riyadh**

- Riyadh: the 2% REGA fee is counted on the sale only; whether it is also due when a non-Saudi buys is not settled by the texts read.
- Option `riyadh_buyer_share` (default 0.0): part of the 5% Real Estate Transaction Tax the buyer bears; the law makes the seller liable, so 0 by default.

**Abu Dhabi**

- Abu Dhabi: the 2% fee is split half and half; the official pages let the parties choose and give no default.
- Option `abu_dhabi_buyer_share` (default 0.5): buyer's part of the 2% registration fee; the DARI application lets the parties set it and states no default, so half is assumed.

**Lisbon**

- Lisbon: the buyer stays non-resident and does not let at a capped moderate rent; either would cancel the difference to the normal IMT bands.
- Lisbon, Madrid, New York: yearly property tax is set on an official tax value, not the price; it is left out until you set 'tax value as a share of price'.
- Lisbon: AIMI is per owner on all Portuguese homes; this one home is the only one. It can be credited against tax on the rent, which the calculator does not do.
- Lisbon: the standard 25% rate; a single lease of 5 to 10 years for permanent housing would pay 15%, and a capped moderate rent 10%.
- Lisbon: the rate of the taxed half is set with no other income counted (the law looks at worldwide income) and without the inflation coefficient on the purchase price.

**Madrid**

- Madrid: the base is the price; the official reference value is used instead when it is higher.
- Madrid: the owner lives outside the EU and EEA, so 24% of the gross rent with no expenses; an EU or EEA resident pays 19% of net rent.

**Paris**

- Paris: notary's disbursements and any discount on the regulated fee are left out.
- Paris: taxe foncière = 20.5% of half the cadastral rental value; smaller rates of other bodies and state fees are left out.
- Paris: actual expenses regime; net rent = rent less property tax (and building charges if included); the lower average-rate option is not used.
- France: social charges at 17.2%; a person insured in the EEA, Switzerland or the UK pays 7.5% instead.
- Option `paris_rental_value_share` (default None): the official cadastral rental value as a share of the market rent; the property tax base is half of it. Not known from the price, so the tax is left out until you set it.

**New York City**

- New York: a 2-page deed ($42 with the cover page) plus the $125 transfer report fee.
- New York: the city values a condo as a rental building, usually well below its price; set 'tax value as a share of price' to include the tax.
- New York: the landlord elects to be taxed on net rent, files as a single person and has no other US income; depreciation is not deducted (and so not recaptured on sale).
- New York: the gain is the only income in the year of sale; federal thresholds are the 2025 ones on the IRS page read.
<!-- assumptions:end -->

## 6. Exchange rates

Amounts are converted at one set of rates, read on the date in [`data/fx.json`](data/fx.json): the dirham and riyal
pegs from official UAE and Saudi sources, and euro reference rates of the European Central Bank for the pound, euro and
Singapore dollar. A different rate changes the dollar totals, not the share of the price.

## 7. What is not modelled

Agents (unless set), mortgage costs and mortgage registration, valuation and survey fees, lawyers, insurance, repairs,
vacancy, furniture, utilities paid by the owner between tenants, inheritance and wealth taxes other than Lisbon's AIMI,
tax in the owner's home country and treaty relief, residence permits, and any change in rates during the period.
