"""Step 7. Clean customer counts, add market concentration and put the columns in their final order.

In:  build/panel_with_reform.parquet, build/market_concentration.csv, data/coding/customer_count_*.csv,
     utility_panel/column_dictionary.csv
Out: build/eia861_panel.parquet
"""
import numpy as np
import pandas as pd
from common import BUILD, KEY, ROOT, coding

p = pd.read_parquet(BUILD / "panel_with_reform.parquet")

# ---------------------------------------------------------------- customers for totals and shares
p["behind_the_meter_row"] = p.entity_type.astype(object).eq("Behind the Meter")     # rooftop solar companies
p["us_territory_row"] = p.state.isin(["PR", "VI", "GU", "AS", "MP"])
flags = {(int(r.utility_id_eia), int(r.year)): r.flag for r in coding("customer_count_flags.csv").itertuples()}
p["eia_anomaly_flag"] = [flags.get(k, "") for k in zip(p.utility_id_eia, p.year)]
p["customers_clean_method"] = ""
clean = p.customers_distribution.astype(float)
drop = p.behind_the_meter_row | p.us_territory_row | p.eia_adjustment_row
clean[drop] = np.nan
p.loc[drop, "customers_clean_method"] = "excluded"
for r in coding("customer_count_fixes.csv").itertuples():       # EIA reports far too many delivery-only customers in these years
    u, source = int(r.utility_id_eia), r.use_delivery_only_count_from
    for i in p.index[p.utility_id_eia.eq(u) & p.year.eq(int(r.year))]:
        other = p[p.utility_id_eia.eq(u) & p.year.eq(int(source)) & p.state.eq(p.at[i, "state"])]
        clean[i] = float(p.at[i, "customers_bundled"]) + float(other.customers_delivery_only.iloc[0])
        p.at[i, "customers_clean_method"] = f"delivery-only count from {source}"
p["customers_distribution_clean"] = clean

# ---------------------------------------------------------------- market concentration of the state, shopping by customers of the utility
m = pd.read_csv(BUILD / "market_concentration.csv").rename(columns=lambda c: c if c in ("state", "year") else "mkt_" + c)
p = p.merge(m, on=["state", "year"], how="left")
for new, part, whole in (("utility_shopping_pct", "mwh_delivery_only", "mwh_distribution"),
                         ("utility_res_shopping_pct", "res_mwh_delivery_only", "res_mwh_distribution")):
    p[new] = (100 * p[part].fillna(0) / p[whole].where(p[whole] > 0)).clip(0, 100)
blank = p.short_form | (p.state.eq("TX") & p.utility_shopping_pct.fillna(0).eq(0))      # not reported, not zero
p.loc[blank, ["utility_shopping_pct", "utility_res_shopping_pct"]] = np.nan

p = p[pd.read_csv(ROOT / "utility_panel" / "column_dictionary.csv").iloc[:, 0].tolist()]
assert not p.duplicated(KEY).any()
p.to_parquet(BUILD / "eia861_panel.parquet", index=False)
print("Final panel:", p.shape)
