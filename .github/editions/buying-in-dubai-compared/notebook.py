# %% [markdown]
# # Buying a home in Dubai, compared: starter notebook
#
# Taxes and government fees a foreign non-resident individual pays to buy, hold, let and sell a home in Dubai and
# eight other places, each figure with its official source. Made by [Taza](https://taza.ae/), a Dubai company that
# makes a free map of Dubai homes and publishes open data and tools about the city.
#
# Calculator: [taza-ae.github.io/buying-in-dubai-compared](https://taza-ae.github.io/buying-in-dubai-compared/) ·
# GitHub: [taza-ae/buying-in-dubai-compared](https://github.com/taza-ae/buying-in-dubai-compared) ·
# Homes for sale in Dubai: [taza.ae/buy](https://taza.ae/buy/)
#
# Reference information, not tax or legal advice.

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 80)


def table(name):
    """Find a CSV of the dataset on Kaggle; elsewhere read it from GitHub."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return pd.read_csv(hits[0])
    return pd.read_csv(f"https://raw.githubusercontent.com/taza-ae/buying-in-dubai-compared/main/data/{name}")


example = table("example-usd-1m.csv")
records = table("records.csv")
gaps = table("gaps.csv")
example[["place", "buy_usd", "hold_5y_usd", "sell_usd", "total_usd", "total_share_of_price", "total_is_lower_bound"]]

# %% [markdown]
# ## The USD 1 million example, by stage
#
# Bought, let five years at 5% gross rent, sold after 3% growth a year. Places marked `*` have incomplete totals,
# so their bars are lower bounds: a gap, or a yearly tax left out because it needs the home's official tax value.

# %%
ex = example.sort_values("total_share_of_price").copy()
ex["label"] = ex["place"] + ex.apply(
    lambda r: " * (lower bound)" if str(r["total_is_lower_bound"]).lower() == "true" else "", axis=1)
fig, ax = plt.subplots(figsize=(9, 4.5))
left = pd.Series(0.0, index=ex.index)
for col, name, colour in (("buy_usd", "Buying", "#257de0"), ("hold_5y_usd", "Five years of letting", "#12a594"),
                          ("sell_usd", "Selling", "#f2a600")):
    share = ex[col] / 1_000_000 * 100
    ax.barh(ex["label"], share, left=left, color=colour, label=name)
    left += share
ax.set_xlabel("% of the price")
ax.set_xlim(0, left.max() * 1.08)
ax.legend(loc="lower right", frameon=False)
ax.set_title("Taxes and fees on a home worth USD 1 million")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## What Dubai charges, record by record

# %%
records[records.place == "dubai"][["slot", "title", "value", "unit", "payer", "effective_from", "source_urls"]]

# %% [markdown]
# ## What no official source answered

# %%
gaps.groupby("place").size().rename("gaps")

# %% [markdown]
# Credit: Source: Taza (https://taza.ae), buying-in-dubai-compared. Records CC BY 4.0.
