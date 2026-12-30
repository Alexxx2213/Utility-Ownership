# Gas panel, 1997-2025

| File | What it is |
|---|---|
| `gas_panel_main_columns.csv` | **Start here.** The 20 columns used most, opens in Excel. One row per gas company, state and year, only rows with customers: 44,615 rows |
| `gas_panel_all_columns.csv` | Every row and column: 47,290 rows, 74 columns |
| `gas_panel.parquet` | The same data as `gas_panel_all_columns.csv`, in the format the scripts read |
| `column_dictionary.csv` | What each column means |
| `gas_foreign_share_by_state_year.csv` | Percent of gas customers with a foreign-controlled company, by state and for the US |
| `gas_deals_and_data.csv` | Each gas deal from 2001 to 2025, with years of residential price before and after. `price_usable = Y` means at least three on each side |
| `gas_never_sold.csv` | Companies with the same US owner since 1997, for comparison: at least 10,000 customers and 20 years of prices |

The panel holds customers, gas delivered, revenue and average prices from EIA-176, by type of customer, and the owner of each company at the end of each year.

## How to use it
- In Excel, open `gas_panel_main_columns.csv`. In Stata or R, use either CSV. In Python, `pandas.read_parquet("gas_panel.parquet")` is fastest.
- **Sales and transport:** `sales` columns cover gas sold by the company. `transport` columns cover gas the customer bought from someone else and the company only delivered. Customers are the sum of both.
- **Prices:** `price_*` is sales revenue divided by sales volume. Transport is left out because its revenue does not include the gas. Where many customers buy elsewhere, the price covers only those who stayed.
- **Flags:** unusual prices and jumps in customers are marked, not deleted. Use the prices where `price_*_flag` is `ok`, and look at `customers_flag` before comparing years.
- **Totals:** leave out rows with `duplicate_customers = Y`. The main-columns file already leaves them out.
- **One company over time:** use `system_id`, which joins old and new IDs.

## Limits
- **Owners:** known for 92 percent of customers in 2025. City and other public systems are 7 percent, and under 1 percent are unknown. In the shares, all of these count as not foreign.
- **Owners not checked one by one:** owners before 2001, and changes without a `start_deal_id` in `data/coding/gas_owner_spells.csv`. They come from general company history.
- **Prices** cover customers who buy the gas from the utility. They are not comparable where many choose another supplier, as in Georgia and Ohio.
- **SEMCO (Michigan), 2022:** no customer count, so the foreign share for that year is too low.
- EIA-176 has no reliability data.
- Some rows are pipelines or other companies that deliver to a few large users, not local gas utilities.

Source: EIA-176, through PUDL.
