# How to run

One notebook, [`notebooks/run_all.ipynb`](notebooks/run_all.ipynb), rebuilds the electric utility panel, the gas panel, the owner of each utility and the foreign shares from the raw data. The raw data are in this repository, so nothing else has to be downloaded.

You need Python 3.12 or newer, about 500 MB of disk space, and about one minute for the run.

## 1. Install (once)

Get the repository and open a terminal in its folder:

```
git clone https://github.com/alexxx2213/utility-ownership.git
cd utility-ownership
```

**Windows (PowerShell)**

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**Mac**

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## 2. Run

**Windows**

```
.venv\Scripts\python -m notebook notebooks/run_all.ipynb
```

**Mac**

```
.venv/bin/python -m notebook notebooks/run_all.ipynb
```

The notebook opens in the browser. Choose **Run > Run All Cells**.

The scripts also run one by one in the order of their numbers, for example `python scripts/01_read_texas_from_eia861.py`. One exception: run alone, step 8 reads the published panel and overwrites the two tables in `comparison_group/`. The notebook runs it in a separate folder.

## 3. What you get

Everything new goes to the folder `build/`, which is not uploaded to GitHub. The published files do not change.

| File in `build/` | What it is |
|---|---|
| `eia861_panel.parquet` | The panel: 96,399 rows, 129 columns |
| `gas_panel.parquet` | The gas panel: 47,290 rows, 74 columns |
| `electric_panel_*.csv`, `gas_panel_*.csv` | CSV copies of both panels: main columns, and all columns |
| `gas_foreign_share_by_state_year.csv`, `gas_deals_and_data.csv`, `gas_never_sold.csv` | Gas tables described in `gas_panel/` |
| `parents_by_eia_id.csv`, `parents_by_ferc_id.csv` | Owner of each electric utility by year |
| `state_reform.csv`, `market_concentration.csv` | State tables behind the `state_*` and `mkt_*` columns |
| `foreign_shares.csv`, `pjm_ownership_by_year.csv` | Foreign shares by area and year |

The notebook compares the new panel with the one in `utility_panel/` cell by cell. There should be no differences.

A different version of pandas may change the bytes of a file, but not the values in it.

## 4. What each script does

| Script | What it does |
|---|---|
| `01_read_texas_from_eia861.py` | Reads the Texas wires companies from the original EIA-861 files |
| `02_build_eia861_panel.py` | Customers, sales, prices and reliability by utility, state and year |
| `03_build_parents.py` | Owner of each utility by year, from FERC Form 1 page 102 |
| `04_add_texas_and_parents.py` | Adds both to the panel |
| `05_state_reform.py` | Retail choice and generation policy |
| `06_market_concentration.py` | Concentration of retail supply and generation |
| `07_finish_panel.py` | Clean customer counts, final columns |
| `08_comparison_group.py` | Which deals can be studied, and what to compare them with |
| `09_foreign_shares.py` | Share of customers with a foreign-controlled utility |
| `10_gas_panel.py` | Customers, volumes, revenue and prices by gas company, state and year |
| `11_gas_owners.py` | Owner of each gas company, foreign shares, and which gas deals can be studied |
| `12_data_summary.py` | Descriptive statistics of the deal list and both panels |
| `13_csv_files.py` | CSV copies of both panels |

`common.py` holds the folder names. `optional_download_ferc1.py` is not needed for the run.

## 5. Changing a coding decision

Every hand-made decision is in a table in [`data/coding`](data/coding). Change the table, run the notebook again, and the last sections show what moved. For example, to change the owner of a utility, edit `parent_overrides.csv` or `parent_corrections.csv`.

The raw data and their sources are listed in [`data/raw/README.md`](data/raw/README.md).

## Not rebuilt here

The deal lists are collected by hand from filings and orders, so no script makes them. The charts in `figures/` are not made by the notebook either.
