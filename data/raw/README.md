# Raw data

About 114 MB in total; the largest file is 10.7 MB.

| Files | What it is | Years | Source | Downloaded |
|---|---|---|---|---|
| `eia861/f861YYYY.zip` (25 files) | Original EIA-861 survey files | 2001-2025 | [EIA-861](https://www.eia.gov/electricity/data/eia861/) | 2026-12-21 |
| `pudl/core_eia861__yearly_*.parquet` (4 files) | EIA-861 tables, cleaned: sales, reliability, short form, activities | 2001-2025 | PUDL | 2026-11-23 |
| `pudl/out_eia__yearly_generators.parquet` | Power plants: capacity, fuel, output (EIA-860, EIA-923) | 2001-2025 | PUDL | 2026-12-25 |
| `pudl/core_eia860__scd_ownership.parquet` | Owners of each power plant (EIA-860) | 2001-2025 | PUDL | 2026-12-25 |
| `pudl/core_eia860__scd_utilities.parquet` | Addresses of plant owners (EIA-860) | 2001-2025 | PUDL | 2026-12-25 |
| `pudl/core_eia176__yearly_gas_disposition_by_consumer.parquet` | Gas customers, volumes and revenue by company and state (EIA-176) | 1997-2025 | PUDL | 2026-12-29 |
| `eia176/eia176_company_names_2003_2024.csv` | Company names for the gas IDs | 2003-2024 | [EIA-176](https://www.eia.gov/naturalgas/ngqs/) company lists | not recorded |
| `ferc1/page102_text_1994_2025.csv` | Text of FERC Form 1 page 102, "Control Over Respondent" | 1994-2025 | FERC Form 1, through PUDL | 2026-11 |
| `ferc1/form1_filers_by_year.csv` | Which companies filed Form 1 in each year | 1994-2025 | FERC Form 1, through PUDL | 2026-11 |
| `ferc1/ferc1_eia_ids.csv` | FERC and EIA IDs of the same company | | PUDL | 2026-11 |
| `ferc1/ferc1_investment_om_1994_2025.csv` | Investment and costs by FERC respondent and year, in dollars: plant additions, plant balances, operation and maintenance. Not merged into the panel yet. Owners: join `parent_companies/utility_year_parents_ferc1.csv` on `utility_id_ferc1` and `year` | 1994-2025 | FERC Form 1, through PUDL | 2026-11 |
| `ferc1/sec_10k_filers.csv` | Companies that filed a 10-K, alone or with a parent | 1993-2022 | SEC EDGAR filing headers, through PUDL | 2026-11 |

## Links

- **EIA-861:** `https://www.eia.gov/electricity/data/eia861/archive/zip/861_YYYY.zip` for 2001-2011, `.../archive/zip/f861YYYY.zip` for 2012-2024, and `https://www.eia.gov/electricity/data/eia861/zip/f8612025.zip`. The files are renamed to one pattern. `eia861/SHA256SUMS.txt` has their checksums.
- **PUDL** (Public Utility Data Liberation project, [catalyst.coop/pudl](https://catalyst.coop/pudl/), CC BY 4.0): `https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/NAME.parquet`. This address always gives the newest version, which can differ from the files here.

## Not here

The five files in `ferc1/` are extracts, not the original databases. The original FERC Form 1 databases are too large for this repository. `scripts/optional_download_ferc1.py` downloads 1994-2020 and gives the address for 2021-2025. No script here repeats the step from those databases to the page 102 text or the investment table.
