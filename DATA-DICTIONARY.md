# Data dictionary

Every file in `data/` and every column. Amounts are in the currency named on the row; shares are fractions (0.04 =
4%). Dates are ISO `YYYY-MM-DD`. An empty cell means "none" for an end date and "not known" everywhere else.

## data/places/&lt;place&gt;.json

The source of truth, one file per place; everything else is built from these by `tools/build.py`.

| Key | What it holds |
|---|---|
| `place`, `name`, `long_name`, `country`, `currency` | Id used in the code (`dubai`), display name, name with country, ISO currency code |
| `scope_note` | Which level of government the rules come from (city, emirate, region, country) |
| `records[]` | The answers, one per question or per part of one (see records.csv below for the fields) |
| `sources{}` | The official pages and laws, by id (see sources.csv below), with `check`: phrases the source check looks for, `rendered`: true when the page builds its text in a browser |
| `gaps[]` | Questions with no official answer found: `slot`, `why`, `tried` (pages tried) |
| `model.terms[]` | How records become amounts: `id`, `label`, `record`, `stage` (buy, year, sell, gain, withheld_rent, withheld_sale), `base` (price, rent, net_rent), `calc` (`type`: rate, fixed, band_fixed, progressive, slab, with its rate, amount or bands), `share`, `base_share`, `group` (tax, fee, charge), `deductible`, `assumption` |
| `model.options{}` | Inputs only this place has, with their default and meaning |

## data/records.csv

| Column | Meaning |
|---|---|
| `place` | Place id |
| `id` | Record id, `<place>.<slot>` |
| `slot` | Which of the twelve questions it answers (see METHOD.md, section 2) |
| `title` | What the figure is, in plain English |
| `value` | The figure: a number, or JSON for bands and several parts |
| `unit` | What the number is (share of the price, amount in local currency, share of the rent...) |
| `formula` | How it is applied, in words |
| `payer` | Who pays it, as the source says |
| `effective_from` | Date it applies from, where the source gives or implies one |
| `effective_to` | Date it stopped applying; empty while in force |
| `checked` | Date the source was last read |
| `kind` | `primary` (read from an official source) or `derived` (worked out by Taza; one record) |
| `evidence` | `stated` (the source says it) or `absence` (an official text sets one rule for all and has no such charge) |
| `source_ids` | Ids of the sources, first one quoted, separated by spaces |
| `source_urls` | Their URLs, in the same order |
| `quote` | A short phrase copied from the first source |
| `note` | Context, exceptions and announced changes |

## data/gaps.csv

| Column | Meaning |
|---|---|
| `place` | Place id |
| `slot` | The question left without an official answer |
| `why` | What was found and why it does not settle the question |

## data/sources.csv

| Column | Meaning |
|---|---|
| `place` | Place id (a source used by two places is listed under each) |
| `source_id` | Id used in the records |
| `title` | Title of the law or page |
| `publisher` | The body that publishes it |
| `url` | Address read |
| `doc_date` | Date of the document, where it has one |
| `language` | Language of the text read, and which version prevails where the source says |
| `checked` | Date it was last read |
| `archive` | Internet Archive copy, where one could be made |

## data/example-usd-1m.csv

The worked example: USD 1 million, five years, 5% gross rent, 3% growth, no agents, legal defaults for who pays.

| Column | Meaning |
|---|---|
| `place` | Place id |
| `currency` | Local currency |
| `price_local` | The price in local currency at the rate in fx.json |
| `buy_usd` | Taxes and fees on the purchase, US dollars |
| `hold_5y_usd` | Yearly taxes on owning and on the rent, over five years, US dollars |
| `sell_usd` | Taxes and fees on the sale and tax on the gain, US dollars |
| `total_usd` | The sum of the three |
| `total_share_of_price` | `total_usd` ÷ the price |
| `total_is_lower_bound` | `true` when the total is incomplete, so the real amount is higher: a slot is a gap or a yearly tax is left out (Riyadh, New York City, Madrid, Lisbon, Paris at the defaults) |
| `with_building_charges_usd` | The total with building service charges counted, using Taza's own Dubai service-charge figure from its yields study (Dubai only; no place has an official figure) |
| `not_found_in_official_sources` | Slots that change the total and are gaps, separated by spaces |
| `not_computed_without_tax_value` | Yearly taxes left out because they need the home's official tax value |

## data/fx.json

`rates`: local currency per US dollar; `date`: the day of the rates; `sources`: where each rate comes from.

## tests/vectors.json and tests/hand_checked.json

Inputs and expected results that both libraries must match to the cent, and a few amounts worked out by hand with the
working shown.
