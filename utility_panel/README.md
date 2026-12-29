# Utility panel, 2001-2025

| File | What it is |
|---|---|
| `eia861_panel_v3.parquet` | 96,399 rows, 129 columns. One row per `utility_id_eia`, `state` and `year`; no duplicates |
| `column_dictionary.csv` | Every column: group, type, non-missing rows, description |
| `deal_eia_crosswalk_v2.csv` | Deals matched to EIA utility IDs: 239 rows, 88 deals |

Open the panel with `pandas.read_parquet("eia861_panel_v3.parquet")`.

## What is in the panel
1. EIA-861 customers, sales, revenue, prices and reliability.
2. Parent company columns (`parent_*`), from `parent_companies/`.
3. State electricity reform (`state_*`, `utility_choice_*`).
4. State market concentration and retail competition (`mkt_*`).

## How to use it
- **For customer totals and shares, use `customers_distribution_clean`.**
- A utility is foreign-controlled if `parent_foreign_control` is `Y`. Blank means no parent record; most of these are municipals, co-ops, retail marketers and small companies.
- Before using `mkt_retail_hhi`, check that `mkt_retail_market_flag` is `ok`.
- For utility-level work on retail choice, use `utility_choice_full`, not the state column.

Check value: foreign-controlled utilities serve 6.14% of US distribution customers in 2025, 38.14% in New England and 38.89% in New York State.

## Known gaps
- **Texas wires companies** (Oncor, CenterPoint, two AEP Texas companies, TNMP) have no usable customer counts for 2004-2012, so US shares for those years are slightly too high (2008: 5.09%, or 4.87% with the gap interpolated). For 2013-2019 they have customer counts but no sales.
- Generation HHI starts in 2003. Retail HHI is blank in states with no competitive retailers.
- `state_iou_self_supply_pct` is blank for Texas and Nebraska.
- EIA-861 for 2019 lacks some small utilities.
- Bundled prices in New England are not comparable over time, because reporting rules changed.
- AES Ohio 2025: the minority holder (CDPQ) is named but its percent is blank and `parent_ownership_pct` shows 100. The deal list gives about 30%.
- The panel ends in 2025. The AES and Cleco deals that closed in December 2026 are not reflected.

## The crosswalk
- `deal_key` 1-49 are the original deals. C01-C38 are `original_id` in `new_deals/all_deals_combined.csv`, whose `combined_id` equals `deal_id` in the national list. P03 is one extra gas candidate. **Deals added to the national list in December 2026 are not matched yet.**
- `id_system`: `eia861` (electric) or `eia176` (gas). `match_confidence`: `exact`, `inferred` or `related`.
- Its deal status columns are from November 2026 (AES still shows as pending). Take status from the deal lists.

## Sources
EIA-861 as processed by Catalyst Cooperative's PUDL project, plus the original EIA files for the Texas companies; FERC Form 1; EIA-860 and EIA-923 through PUDL; state laws and EIA status reports for the reform dates.
