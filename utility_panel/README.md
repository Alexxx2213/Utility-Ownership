# Utility panel, 2001-2025

| File | What it is |
|---|---|
| `eia861_panel.parquet` | One row per electric utility, state and year: 96,399 rows, 129 columns |
| `column_dictionary.csv` | What each column means |
| `deal_eia_crosswalk.csv` | Links `deal_id` in the national deal list to EIA utility IDs |
| `pjm_ownership_by_year.csv` | PJM customers under foreign control and under foreign minority stakes, percent, including stakes in transmission affiliates |

The panel holds customers, sales, prices and reliability (EIA-861), the parent company (`parent_*`), state electricity reform (`state_*`, `utility_choice_*`) and market concentration (`mkt_*`).

## How to use it
- Open it with `pandas.read_parquet("eia861_panel.parquet")`.
- For customer totals and shares, use `customers_distribution_clean`.
- A utility is foreign-controlled if `parent_foreign_control` is `Y`. Blank means no parent record, mostly municipals and co-ops.
- Use `mkt_retail_hhi` only where `mkt_retail_market_flag` is `ok`.

## Limits
- **Texas:** the large wires companies have no usable customer counts for 2004-2012 and no sales for 2013-2019. The US foreign share for 2008 is 5.09% here, or 4.87% with the gap interpolated.
- **New England:** bundled prices are not comparable over time, because reporting rules changed.
- **AES Ohio 2025:** the roughly 30% held by CDPQ (Canada) has no percentage in the panel.
- **Crosswalk:** covers deals 1-87 and all deals between US owners that have electric customers. Gas deals after number 87 are not matched yet.

Sources: EIA-861, EIA-860 and EIA-923 (mostly through PUDL), FERC Form 1, and state laws for the reform dates.
