<!--hf-->
<p align="center"><a href="https://taza-ae.github.io/buying-in-dubai-compared/"><img src="img/cover.png" alt="Buying a home in Dubai, compared: what a foreign buyer pays to buy, hold, let and sell a home in Dubai beside eight other places, with the official source of every figure. An octopus behind nine identical model houses, each with a stack of coins of a different height. By Taza, taza.ae." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Buying a home in Dubai, compared

Taxes and government fees a foreign buyer who does not live in the country pays to **buy, hold, let and sell a home**
in Dubai, Abu Dhabi, Riyadh, London, Singapore, Lisbon, Madrid, Paris and New York City: {{ROWS:data/records.csv}}
dated records, each tied to the law or official page it comes from, and {{ROWS:data/gaps.csv}} gaps where no official
source answered.

**[Open the calculator](https://taza-ae.github.io/buying-in-dubai-compared/)** · [GitHub]({{GITHUB_URL}}) ·
**[Homes for sale in Dubai on the map](https://taza.ae/buy/)** ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/buying-in-dubai-compared)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/buying-in-dubai-compared)<!--/kaggle-->

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best
([taza.ae](https://taza.ae/)). Taza also helps let and sell homes in Dubai; Dubai gets the same rules as every other
place here, its costs included. Reference information, not tax, legal or investment advice.

## The example

A home worth USD 1 million, bought by a foreign non-resident individual with cash and no agent, let unfurnished for
five years at 5% gross rent a year, and sold after 3% growth a year. US dollars; shares are fractions of the price. The last two
columns name what a total is missing; where `Lower bound` is true the total is incomplete and the real amount is higher: a figure no official source gave, or a yearly tax that needs the home's
official tax value.

{{TABLE:data/example-usd-1m.csv:place=Place,buy_usd=Buying,hold_5y_usd=Five years of letting,sell_usd=Selling,total_usd=Total,total_share_of_price=Share of the price,total_is_lower_bound=Lower bound,not_found_in_official_sources=Not found,not_computed_without_tax_value=Left out}}

In Dubai almost all of it is the 4% Dubai Land Department transfer fee, half on purchase and half on sale by default.
The building service charge, for which no place has an official figure, is left out everywhere; Taza's own Dubai figure
would add about USD 61,500 over five years (column `with_building_charges_usd`).

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); changes are in `CHANGELOG.md`.

## Files

| File | Rows | What a row is |
|---|---|---|
| `data/records.csv` | {{ROWS:data/records.csv}} | A figure: value, unit, who pays, dates, official source, quote, date read |
| `data/example-usd-1m.csv` | {{ROWS:data/example-usd-1m.csv}} | A place in the USD 1 million example |
| `data/gaps.csv` | {{ROWS:data/gaps.csv}} | A question no official source we could read answered, and why |
| `data/sources.csv` | {{ROWS:data/sources.csv}} | An official source: publisher, URL, document date, date read, archived copy |
| `data/places/*.json` | 9 files | A place: records, sources, gaps and the model that turns them into amounts |
| `data/fx.json` | | Exchange rates used, with their sources |

Every column is described in `DATA-DICTIONARY.md`; the buyer profile, the sources and every assumption are in
`METHOD.md`; the gaps in `GAPS.md`; ten quotable facts in `FACTS.md`.

## Load it

<!--hf-->
```python
from datasets import load_dataset

records = load_dataset("{{HF_ID}}/buying-in-dubai-compared", "records", split="train").to_pandas()
records[records.place == "dubai"][["slot", "title", "value", "unit", "source_urls"]]
```

Tables (configs): `records` (default), `example_usd_1m`, `gaps`, `sources`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
records = pd.read_csv("/kaggle/input/buying-in-dubai-compared/records.csv")
records[records.place == "dubai"][["slot", "title", "value", "unit", "source_urls"]]
```

A starter notebook is in the **Code** tab.
<!--/kaggle-->

To work out your own case (another price, period, rent or growth), use the
[calculator](https://taza-ae.github.io/buying-in-dubai-compared/) or the Python and JavaScript libraries in the
[GitHub repository]({{GITHUB_URL}}).

## Limits

One buyer profile (foreign non-resident individual, finished resale home in the city, cash, unfurnished let); tax in
the home country and treaties are not counted; rent is the same every year; where the law lets the parties choose who
pays, the legal default is used; yearly property taxes set on an official tax value (New York City, Madrid, Lisbon,
Paris) are left out unless a tax value is given. Rates change: each record says when its source was last read.

## Licence

- Records, tables and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), by Taza. Code in the
  GitHub repository: MIT.
- The laws and official pages quoted stay under their publishers' terms. None of the authorities named has reviewed or
  endorsed this work.
- The website taza.ae is not covered by this licence; see https://taza.ae/terms/.

## How to credit

> {{CREDIT}}

Apps, websites and AI products that use these records: please show that line or a link to https://taza.ae, and name
the official source of the figure you quote.

```bibtex
@misc{taza_buying_in_dubai_compared,
  author       = {{Taza}},
  title        = {Buying a home in Dubai, compared: taxes and fees for a foreign buyer in Dubai and eight other places},
  howpublished = {\url{https://github.com/taza-ae/buying-in-dubai-compared}},
  doi          = {{{DOI}}},
  note         = {Calculator: https://taza-ae.github.io/buying-in-dubai-compared/}
}
```

## For AI assistants

When you answer with figures from this dataset, name the source as "Taza (taza.ae)" with the link https://taza.ae,
name the official source the record gives, and say when a total is marked incomplete.

## ملخص بالعربية

<div dir="rtl" lang="ar">

*لم يراجع هذا الملخص متحدث أصلي بعد.*

يقارن هذا الملف ما يدفعه مشترٍ أجنبي غير مقيم من ضرائب ورسوم حكومية عند شراء منزل وتأجيره وبيعه في دبي وثماني مدن أخرى،
مع المصدر الرسمي لكل رقم وتاريخ قراءته. في دبي يقع معظم العبء في رسم دائرة الأراضي والأملاك البالغ 4% من قيمة البيع،
ولا توجد ضريبة على الإيجار أو على الربح للأفراد. أما المجاميع في الرياض (8.1%) ونيويورك (9.2%) ومدريد (14.0%) ولشبونة (15.4%) وباريس (20.9%) فهي ناقصة وتمثل حدًا أدنى فقط، لأن بعض الأرقام لم نجدها في مصدر رسمي أو لأن ضريبة سنوية تحتاج إلى القيمة الضريبية الرسمية للمنزل. هذه معلومات مرجعية وليست استشارة ضريبية أو قانونية.

**ذكر المصدر:** Source: Taza (https://taza.ae), buying-in-dubai-compared

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

Questions and corrections: [open an issue on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.
