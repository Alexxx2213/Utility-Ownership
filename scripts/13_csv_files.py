"""Step 13. CSV copies of the two panels, for Excel, Stata and R.

*_main_columns.csv: the columns used most. Only rows with customers, the same rows as in the descriptive statistics:
  electric without retail power marketers, gas without customers reported twice.
  Prices and outage numbers are rounded to 3 decimals.
*_all_columns.csv: every row and column of the Parquet file.
in_pjm (electric, main columns): Y if the utility reports the PJM balancing authority in any year from 2013, used for all years,
  or if it is in data/coding/pjm_extra_utilities.csv (left the data before 2013). Same definition as in step 9.

In:  build/eia861_panel.parquet, build/gas_panel.parquet, build/pjm_ownership_by_year.csv, data/coding/pjm_extra_utilities.csv
Out: build/electric_panel_main_columns.csv, build/electric_panel_all_columns.csv,
     build/gas_panel_main_columns.csv, build/gas_panel_all_columns.csv
"""
import pandas as pd
from common import BUILD, coding

PJM_STATES = ["DC", "DE", "MD", "NJ", "OH", "PA", "VA", "WV", "IL", "IN", "KY", "MI", "NC", "TN"]
ELECTRIC = ["utility_id_eia", "utility_name_eia", "state", "year", "in_pjm", "entity_type",
            "customers_distribution_clean", "mwh_distribution", "revenue_usd_distribution", "res_avg_price_bundled_cents_kwh",
            "saidi_wo_med", "saidi_w_med", "saifi_wo_med", "saifi_w_med",
            "parent_ultimate_parent", "parent_control_country", "parent_foreign_control",
            "parent_foreign_minority_holder", "parent_foreign_minority_country", "parent_foreign_minority_pct", "state_choice_status"]
GAS = ["operator_id_eia", "system_id", "company_name", "state", "year",
       "customers_residential", "customers_commercial", "customers_industrial", "customers", "customers_flag",
       "volume_mcf_residential", "volume_mcf", "transport_share_of_volume",
       "price_residential", "price_residential_flag", "price_commercial", "price_commercial_flag",
       "owner", "owner_country", "foreign_controlled"]


def save(d, name):
    # the mark at the start of the file (utf-8-sig) lets Excel read accented letters
    d.to_csv(BUILD / name, index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"{name}: {len(d):,} rows, {d.shape[1]} columns, {(BUILD / name).stat().st_size / 1e6:.1f} MB")


# ---------------------------------------------------------------- electric
e = pd.read_parquet(BUILD / "eia861_panel.parquet")
save(e, "electric_panel_all_columns.csv")

e = e[e.customers_distribution_clean.gt(0)].copy()
key = pd.MultiIndex.from_frame(e[["utility_id_eia", "state"]])
pjm = e.state.isin(PJM_STATES) & e.year.ge(2013) & e.ba_codes.fillna("").str.contains("PJM").astype(bool)
inside = set(key[pjm.to_numpy(bool)]) | {(int(r.utility_id_eia), r.state) for r in coding("pjm_extra_utilities.csv").itertuples()}
e["in_pjm"] = ["Y" if k in inside else "N" for k in key]
e = e[~e.entity_type.eq("Retail Power Marketer").fillna(False).astype(bool)]
e["res_avg_price_bundled_cents_kwh"] = e.res_avg_price_bundled_cents_kwh.astype(float).where(lambda s: s.gt(0))
for c in ELECTRIC:
    if c.startswith(("res_avg", "saidi", "saifi")):
        e[c] = e[c].astype(float).round(3)
e["customers_distribution_clean"] = e.customers_distribution_clean.round().astype("int64")
save(e[ELECTRIC].sort_values(["utility_id_eia", "state", "year"]), "electric_panel_main_columns.csv")

published = pd.read_csv(BUILD / "pjm_ownership_by_year.csv").set_index("year").electric_customers
here = e[e.in_pjm.eq("Y")].groupby("year").customers_distribution_clean.sum()
print("PJM customers, largest difference from step 9 in any year:", int((here - published).abs().max()))

# ---------------------------------------------------------------- gas
g = pd.read_parquet(BUILD / "gas_panel.parquet")
save(g, "gas_panel_all_columns.csv")
g = g[g[["customers_residential", "customers_commercial", "customers_industrial"]].sum(axis=1).gt(0) & g.duplicate_customers.ne("Y")].copy()
for c in ["price_residential", "price_commercial", "transport_share_of_volume"]:
    g[c] = g[c].round(3)
for c in ["customers_residential", "customers_commercial", "customers_industrial", "customers"]:
    g[c] = g[c].round().astype("Int64")
save(g[GAS].sort_values(["operator_id_eia", "state", "year"]), "gas_panel_main_columns.csv")
