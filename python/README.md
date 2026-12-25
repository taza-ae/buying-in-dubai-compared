# buying_in_dubai_compared (Python)

Taxes and government fees a foreign buyer pays to buy, hold, let and sell a home in Dubai and eight other places, each
amount tied to an official source. No dependencies, Python 3.8 or later. Data and full description:
https://github.com/taza-ae/buying-in-dubai-compared

```python
import buying_in_dubai_compared as bdc
bdc.scenario("dubai")["totals_usd"]
bdc.compare(price_usd=500_000, years=10)
```

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know
Dubai homes best: https://taza.ae/. Code MIT, data CC BY 4.0. Not tax or legal advice.
