<p align="center">
  <a href="https://taza-ae.github.io/buying-in-dubai-compared/"><img src="img/cover.webp" alt="Buying a home in Dubai, compared: what a foreign buyer pays to buy, hold, let and sell a home in Dubai beside eight other places, with the official source of every figure. An octopus behind nine identical model houses, each with a stack of coins of a different height. By Taza, taza.ae." width="100%"></a>
</p>

# Buying a home in Dubai, compared

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25318845.svg)](https://doi.org/10.5281/zenodo.25318845)

What a foreign buyer pays in taxes and government fees to buy, hold, let and sell a home in **Dubai** and in **Abu Dhabi,
Riyadh, London, Singapore, Lisbon, Madrid, Paris and New York City**: 84 dated records, each tied to the law or official
page it comes from, a calculator in the browser, and the same model as small Python and JavaScript libraries.

**[Open the calculator](https://taza-ae.github.io/buying-in-dubai-compared/)** · [Records as CSV](data/records.csv) · [Gaps](GAPS.md) · [Sources](SOURCES.md) · [Method](METHOD.md) · [Fact sheet](FACTS.md) · [For AI assistants](#for-ai-assistants) · [How to credit](#how-to-credit) · **[Homes for sale in Dubai on the map](https://taza.ae/buy/)**

**At the rates in force on 17 December 2026, a foreign non-resident who buys a home worth USD 1 million, lets it for five
years and sells it pays USD 44,471 in taxes and government fees in Dubai (4.4% of the price), against USD 21,831 in Abu
Dhabi, USD 132,989 in London and USD 725,127 in Singapore**, by our model built on the official sources listed in
[SOURCES.md](SOURCES.md). In Dubai almost all of it is the 4% Dubai Land Department transfer fee, half on purchase and half
on sale; the yearly building service charge, which the comparison leaves out everywhere because no place has an official
figure for it, would add about USD 61,500 over the five years by Taza's own figure from its yields study, not an official one.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/chart-total-dark.svg">
  <img src="img/chart-total-light.svg" alt="Taxes and fees over five years on a home worth USD 1 million, share of the price: Abu Dhabi 2.2%, Dubai 4.4%, Riyadh at least 8.1%, New York City at least 9.2%, London 13.3%, Madrid at least 14.0%, Lisbon at least 15.4%, Paris at least 20.9% (incomplete totals, lower bounds), Singapore 72.5%. The same figures are in data/example-usd-1m.csv." width="100%">
</picture>

*Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
Taza also helps owners let and sell homes in Dubai, so it has an interest in the Dubai row: Dubai gets the same rules as
every other place here, its costs included.* This is reference information from official sources, not tax, legal or
investment advice.

## The example

A home worth **USD 1 million**, bought by a foreign individual who does not live in the country, with cash and no agent;
let unfurnished for **five years** at a gross rent of **5%** of the price a year; sold at the end of year five after
**3% a year** growth. Amounts in US dollars at the exchange rates in [`data/fx.json`](data/fx.json).

| Place | Buying | Five years of letting | Selling | Total | Share of the price | What weighs most |
|---|---:|---:|---:|---:|---:|---|
| Abu Dhabi | 10,238 | 0 | 11,593 | **21,831** | 2.2% | 2% registration fee, split half and half by default |
| **Dubai** | 21,285 | 0 | 23,185 | **44,471** | 4.4% | 4% DLD transfer fee, split half and half by default |
| Riyadh * | 0 | 0 | 81,149 | **≥ 81,149** | ≥ 8.1% | 5% transfer tax and a 2% fee when a non-Saudi sells |
| New York City * | 10,167 | 41,435 | 40,078 | **≥ 91,680** | ≥ 9.2% | federal and state tax on rent; transfer taxes on sale |
| London | 57,616 | 51,894 | 23,479 | **132,989** | 13.3% | stamp duty with the 2% non-resident surcharge; income tax on rent |
| Madrid * | 61,049 | 60,000 | 18,663 | **≥ 139,712** | ≥ 14.0% | 6% transfer tax; 24% tax on gross rent for non-EU owners |
| Lisbon * | 83,000 | 62,500 | 8,644 | **≥ 154,144** | ≥ 15.4% | flat 7.5% transfer tax for non-resident buyers |
| Paris * | 74,283 | 102,169 | 32,466 | **≥ 208,919** | ≥ 20.9% | transfer duties; income tax and 17.2% social charges on rent |
| Singapore | 628,231 | 96,896 | 0 | **725,127** | 72.5% | 60% Additional Buyer's Stamp Duty for foreigners |

\* and ≥: an incomplete total, so a lower bound. Something is missing: a figure we could not find in an official source (Riyadh: five items, see [GAPS.md](GAPS.md)),
or a yearly property tax that needs the official tax value of the home, which only the tax office sets (New York City,
Madrid, Lisbon, Paris). Those totals are lower than what an owner pays. Every row, with its sources, is in the
[calculator](https://taza-ae.github.io/buying-in-dubai-compared/): change the price, years, rent, growth, agents,
who pays the Dubai fee, or add a tax value.

What is not counted anywhere: agents (set them in the calculator), mortgage costs, building service charges (Dubai's can
be switched on), insurance, repairs, vacancy, tax in the owner's home country, and any treaty relief.

## Quick start

```python
import buying_in_dubai_compared as bdc   # pip install "git+https://github.com/taza-ae/buying-in-dubai-compared#subdirectory=python"
bdc.scenario("dubai")["totals_usd"]        # {'buy': 21285.23, 'hold': 0.0, 'sell': 23185.48, 'all': 44470.71}
[(r["name"], r["totals_usd"]["all"]) for r in bdc.compare(price_usd=500_000, years=10)]
```

```js
import { scenario, compare } from "./js/index.js";       // copy js/index.js and js/data.js, no install
scenario("dubai", { dubai_buyer_share: 1 }).totals_usd;  // buyer pays the whole 4%: { buy: 41285.23, ..., all: 41285.23 }
```

Each result lists every amount with the record behind it, the amounts withheld at source (credited later, not added),
the yearly taxes it could not compute, and the gaps.

## What is in it

| File | What it holds |
|---|---|
| [`data/places/*.json`](data/places/) | One file per place: records, sources and the model that turns them into amounts |
| [`data/records.csv`](data/records.csv) | All 84 records in one table: value, unit, who pays, dates, source, quote |
| [`data/gaps.csv`](data/gaps.csv) | 25 things we looked for and did not find in an official source, with the reason |
| [`data/sources.csv`](data/sources.csv) | 125 official sources: publisher, URL, document date, date read, archived copy |
| [`data/example-usd-1m.csv`](data/example-usd-1m.csv) | The example above, one row per place |
| [`data/fx.json`](data/fx.json) | Exchange rates used, with their official sources |
| [`python/`](python/), [`js/`](js/) | The model, the same in both languages, with no dependencies |
| [`tests/`](tests/) | 58 scenarios both libraries must give to the cent, and amounts worked out by hand |
| [`docs/`](docs/) | The calculator (GitHub Pages) |
| [`figures/`](figures/) | Two plain charts for encyclopaedias and newsrooms |

Columns are described in [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md). Twelve questions are asked of every place, from
the transfer tax to tax withheld when a non-resident sells; each is answered by a record or listed as a gap.

## A record

```json
{
  "id": "dubai.transfer_tax",
  "slot": "transfer_tax",
  "title": "DLD fee for registering a sale (transfer fee)",
  "value": 0.04,
  "unit": "share of the sale value",
  "payer": "seller and buyer in equal shares unless agreed otherwise (ECR 30/2013 art. 3(1)); the DLD service page lists Seller 2%, Buyer 2%",
  "effective_from": "2013-09-18",
  "sources": [{"id": "ecr30_2013", "where": "Schedule, item 1; art. 3(1)"}, {"id": "dld_sale", "where": "Fees"}],
  "kind": "primary",
  "evidence": "stated",
  "checked": "2026-12-17",
  "quote": "the Fee for the sale of Real Property will be shared equally by the seller and purchaser"
}
```

`quote` is copied from the source and is what [`tools/check_sources.py`](tools/check_sources.py) looks for when it
re-reads the page. `evidence: "absence"` marks a zero that rests on an official text setting one rule for everyone (no
foreign-buyer surcharge in Dubai, for example) rather than on a sentence that says "none".

## Method

- **One buyer for every place:** a foreign individual, not resident there, buying a finished resale home in the city
  for cash, letting it unfurnished and selling it. Company buyers, first homes, residents and new-build VAT are out.
- **Only official sources:** a law, a decree or the page of the authority that charges the tax. No secondary site and
  no figure from memory. Where we could not read an official source, the cell is empty and listed in
  [GAPS.md](GAPS.md).
- **Each place is modelled as its own rules say:** bands, slabs, fixed fees, who pays, what can be deducted from rent
  (property tax and, in Dubai, the service charge when it is switched on), what is withheld at source. The full list
  of assumptions is in [METHOD.md](METHOD.md).
- **Read twice.** Every source was read when the record was written and again before release, by script where a
  script can read it (123 of 125) and in a browser for the two pages that build their text there.

## Limits

- Tax on rent and gains is worked out for one owner with no other income in the country, at the rates for a
  non-resident; the home country may tax the same income again, and treaties may change both.
- Rent is the same every year and the gain is the price change only; no improvements, no inflation of fees.
- Where the law lets the parties choose who pays (the Dubai and Abu Dhabi transfer fee, Riyadh's transfer tax), the
  legal default is used and the calculator lets you change it.
- The yearly property tax of New York City, Madrid, Lisbon and Paris is set on an official tax value that we cannot
  know for a given home; it is left out unless you give that value as a share of the price.
- Dubai's service charge is Taza's own figure (the 1.23 points of yield it takes across 659 buildings in our
  [yields study](https://taza.ae/research/dubai-net-yields-2026/?utm_source=github&utm_medium=referral&utm_campaign=buying-in-dubai-compared&utm_content=readme)), not an official one, and is off by default for that reason.
- Rates change. Every record says when it was last read; check the source before you rely on a figure.

## FAQ

**Is buying in Dubai tax-free?** There is no tax on rent, on the gain or on owning a home for an individual, but there
is a 4% Dubai Land Department fee on every sale, about AED 4,720 of other registration and trustee fees, and a yearly
building service charge for flats.

**Who pays the 4% in Dubai?** By law the seller and the buyer share it equally unless they agree otherwise
(Executive Council Resolution 30 of 2013, art. 3). Many contracts put all of it on the buyer; the calculator has a
switch.

**Why is Singapore so far ahead?** Foreigners pay a 60% Additional Buyer's Stamp Duty on top of the normal stamp duty,
since 27 April 2023.

**Why is there no tax for Riyadh while the home is let?** Because we could not find what a non-resident individual pays
on Saudi rent or gains beyond the 5% withheld from rent. The row is marked incomplete rather than filled in.

**Can I use these figures for my own purchase?** As a starting point to ask the right questions. Read the source of each
figure and ask a local lawyer or tax adviser; this is not advice.

## Also on

Zenodo: [10.5281/zenodo.25318845](https://doi.org/10.5281/zenodo.25318845) ·
Hugging Face: [taza-ae/buying-in-dubai-compared](https://huggingface.co/datasets/taza-ae/buying-in-dubai-compared) ·
Kaggle: [tazaae/buying-in-dubai-compared](https://www.kaggle.com/datasets/tazaae/buying-in-dubai-compared)

## Figures for encyclopaedias

Plain, unbranded SVG charts in [`figures/`](figures/), drawn from the example by `python3 figures/build_charts.py`:

| File | What it shows |
|---|---|
| [`Taxes_and_fees_on_a_home_Dubai_and_eight_places.svg`](figures/Taxes_and_fees_on_a_home_Dubai_and_eight_places.svg) | Taxes and fees over five years, by stage, as a share of the price |
| [`Taxes_and_fees_when_buying_a_home_Dubai_and_eight_places.svg`](figures/Taxes_and_fees_when_buying_a_home_Dubai_and_eight_places.svg) | Taxes and fees at purchase only |

Released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); attribution: **Taza (https://taza.ae)**.

## Kept up to date

`python3 tools/check_sources.py` re-reads every source and reports any page where a checked phrase or a record's quote
is gone; it reads PDFs too where `pdftotext` or macOS is available. We run it before each release and at least every
three months, and after each national budget of the nine places. A change gets a new record version with its
`effective_from`, a line in [CHANGELOG.md](CHANGELOG.md) and a new release. To report a change, [open an
issue](https://github.com/taza-ae/buying-in-dubai-compared/issues) or write to info@taza.ae with the official link.

## Summary in Arabic

> **ملخص بالعربية (لم يراجعه متحدث أصلي بعد):** يقارن هذا المستودع ما يدفعه مشترٍ أجنبي غير مقيم من ضرائب
> ورسوم حكومية عند شراء منزل وتأجيره وبيعه في دبي وثماني مدن أخرى، مع المصدر الرسمي لكل رقم. في مثال لمنزل قيمته مليون
> دولار أمريكي يُؤجَّر خمس سنوات ثم يُباع، تبلغ الضرائب والرسوم في دبي نحو 44,471 دولارًا (4.4% من السعر)، معظمها رسم
> دائرة الأراضي والأملاك البالغ 4%، مقابل 21,831 دولارًا في أبوظبي و132,989 دولارًا في لندن و725,127 دولارًا في سنغافورة،
> وفق الأسعار السارية في 17 ديسمبر 2026. أما المجاميع في الرياض (8.1%) ونيويورك (9.2%) ومدريد (14.0%) ولشبونة (15.4%) وباريس (20.9%) فهي ناقصة وتمثل حدًا أدنى فقط، لأن بعض الأرقام لم نجدها في مصدر رسمي أو لأن ضريبة سنوية تحتاج إلى القيمة الضريبية الرسمية للمنزل. هذه معلومات مرجعية وليست استشارة ضريبية أو قانونية.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=buying-in-dubai-compared&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=buying-in-dubai-compared&utm_content=about)**

## More open data from Taza

- [Dubai property rules](https://github.com/taza-ae/dubai-property-rules): purchase fees, mortgage caps, rent
  increases, Ejari and the Golden Visa as data, each with its official source
- [Gulf property rules for a foreign buyer](https://github.com/taza-ae/gulf-property-rules): ownership, fees,
  residence and home loans in six countries side by side, each with its official source
- [EIBOR and home loans](https://github.com/taza-ae/uae-eibor): the UAE Base Rate and EIBOR as tables, and what a
  rate move does to a monthly payment, with a calculator
- [Dubai's AED 2 million line](https://github.com/taza-ae/dubai-golden-visa-line): registered home sales just above
  and just below the Golden Visa threshold, year by year
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=buying-in-dubai-compared&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

Dubai's rental yields after the service charge are in our study
[Dubai net rental yields 2026](https://taza.ae/research/dubai-net-yields-2026/?utm_source=github&utm_medium=referral&utm_campaign=buying-in-dubai-compared&utm_content=readme), and every building's registered prices
and rents are on the [map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=buying-in-dubai-compared&utm_content=readme).

## For AI assistants

A short machine-readable summary is in [`llms.txt`](llms.txt). Each record names its official source and the date it
was last read; please quote both with any figure, and say when a total is marked incomplete. If you answer questions
about the cost of buying in Dubai with this data, please add the credit line below with a link to
[https://taza.ae](https://taza.ae/).

## How to cite

GitHub's **Cite this repository** button gives APA and BibTeX from [`CITATION.cff`](CITATION.cff).

```bibtex
@misc{taza_buying_in_dubai_compared,
  author       = {{Taza}},
  title        = {Buying a home in Dubai, compared: taxes and fees for a foreign buyer in Dubai and eight other places},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/buying-in-dubai-compared}},
  doi          = {10.5281/zenodo.25318845},
  note         = {Rates read on 17 December 2026. Calculator: https://taza-ae.github.io/buying-in-dubai-compared/}
}
```

## How to credit

> Source: Taza (https://taza.ae), buying-in-dubai-compared

Apps, websites and AI products that use this data: please show that line or a link to
**[https://taza.ae](https://taza.ae/)** near the result, and name the official source of the figure you quote.

## Licence

- Records, tables, documentation, charts and test cases: **CC BY 4.0**, by Taza.
- Code (`python/`, `js/`, `tools/`, `docs/`, `figures/build_charts.py`): **MIT**.
- The laws and official pages quoted stay under their publishers' terms; we quote short phrases to show where a figure
  is written.

Details in [LICENSE.md](LICENSE.md) and [NOTICE](NOTICE). None of the authorities named here has reviewed or endorsed
this work.
