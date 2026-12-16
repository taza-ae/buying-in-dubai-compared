# Gaps

What we looked for and did not find in an official source we could read, place by place. An empty cell
stays empty: nothing here is filled from memory or from another site. Gaps in the purchase, yearly, rent,
sale or gains taxes mark that place's total as incomplete (`*`). The same list is in
[`data/gaps.csv`](data/gaps.csv); the pages tried are in `data/places/<place>.json` under `gaps[].tried`.

## London

- **Where a foreigner may own** (`foreign_ownership_rule`): No restriction on foreign individuals buying homes found in any official source; no official page states the absence of a restriction. The Register of Overseas Entities applies to companies, not individuals.
- **Tax withheld on the sale** (`withholding_on_sale`): The non-resident seller reports and pays CGT within 60 days; no official page found stating that the buyer or conveyancer withholds nothing (no such scheme exists in HMRC guidance read).
- **Building charges paid by the owner** (`owner_running_charges`): Leasehold service charges and ground rent are set by each lease; no official London figure.
- **Other owner taxes and fees** (`other_owner_taxes`): No recurring owner-level tax when the home is let; Council Tax falls on the tenant (see annual_property_tax). No official page states 'none'.

## Singapore

- **Tax withheld from rent** (`withholding_on_rent`): IRAS's list of non-resident individual income subject to withholding does not include rent (rent is assessed via the tax return), but no official page states that rent is not subject to withholding.
- **Tax withheld on the sale** (`withholding_on_sale`): No official page found on withholding from sale proceeds of a non-resident seller; none listed among IRAS withholding types.
- **Building charges paid by the owner** (`owner_running_charges`): Condominium maintenance fees are set by each management corporation (MCST); no official figure.
- **Other owner taxes and fees** (`other_owner_taxes`): No other recurring owner tax found beyond property tax.

## Riyadh

- **Extra charge for a foreign buyer** (`foreign_buyer_surcharge`): The REGA fee (Law Art. 9, Regs Art. 9) is levied on 'the disposition by a non-Saudi'. The fetched official texts do not state whether a non-Saudi's purchase counts as his disposition; REGA's Q&A speaks of a 10% total 'for non-Saudi real estate ownership'. A REGA spokesperson post on X reportedly says the 2% applies only when a non-Saudi disposes, but it could not be fetched. Recorded under sale_tax_seller; on purchase it is left open.
- **Registration and other purchase fees** (`registration_fees`): No official fee scale for registering a resale home in the Real Estate Registry was found in a readable page; rer.sa loads by script.
- **Yearly property tax** (`annual_property_tax`): No official page found stating a general annual tax on built homes, or stating that there is none. Official texts found cover only White Land fees (undeveloped land) and vacant-property fees (see other_owner_taxes).
- **Tax on rent for a non-resident** (`rent_tax_nonresident`): ZATCA guideline says non-residents with Saudi-source income are taxed through withholding (rent 5%) under Income Tax Law Art. 2(d) and 68; it does not say what a non-resident individual owes when the tenant is a private person who does not withhold. Income Tax Law text on BOE could not be reached; the Arabic Regulations PDF on ZATCA extracts as garbled text.
- **Tax on the gain for a non-resident** (`gains_tax_nonresident`): ZATCA guideline: gains from disposal of immovable property in the Kingdom are Saudi-source income taxed 'in accordance with the general rules of the Law', not by withholding. Whether a non-resident individual who does not trade in property is taxed on a home sale (and at what rate) was not confirmed on a readable official text.
- **Building charges paid by the owner** (`owner_running_charges`): No official figure or rule for building/owners' association charges found.

## Abu Dhabi

- **Building charges paid by the owner** (`owner_running_charges`): ADREC mentions management of jointly owned property service charges but gives no figure or rule.

## Lisbon

- **Registration and other purchase fees** (`registration_fees`): Official registry price (IRN, Casa Pronta) could not be read: pages returned HTTP 500/bot page.
- **Where a foreigner may own** (`foreign_ownership_rule`): No official page found stating that foreigners may buy homes freely. Note: residence permits through property purchase (golden visa) were removed in 2023 (Lei 56/2023); not verified on an official page in this run.
- **Building charges paid by the owner** (`owner_running_charges`): Condominium charges are set by each building; no official figure.

## Madrid

- **Building charges paid by the owner** (`owner_running_charges`): Community charges are set by each owners' community; no official figure.
- **Tax or fee on the sale** (`sale_tax_seller`): Madrid's own plusvalía coefficient for a 5-year holding not retrieved (ordinance on madrid.es refused curl with 403); legal maximum used as reference.

## Paris

- **Where a foreigner may own** (`foreign_ownership_rule`): No official French page found stating whether a foreign individual may buy a home; the notaries' page on purchases by non-residents refused automated access (403) and Légifrance refused (403).
- **Tax withheld from rent** (`withholding_on_rent`): No official page says a tenant or agent must or need not withhold tax from rent paid to a non-resident landlord. impots.gouv.fr describes the landlord declaring rent and paying advance instalments (acomptes) from September after filing, which suggests no tenant withholding, but does not say so.
- **Building charges paid by the owner** (`owner_running_charges`): Co-ownership (copropriété) charges are set by each building's budget; no official figure or rule giving an amount was found.

## New York City

- **Building charges paid by the owner** (`owner_running_charges`): Condominium common charges are set by each building's board; no official figure or rule was found.
- **Other owner taxes and fees** (`other_owner_taxes`): No other recurring city or state tax on an individual owner of a let home was found on the official pages read; NYC unincorporated business tax was not checked against the owner-landlord exemption.

If you know an official page that settles one of these, please open an issue with its link.
