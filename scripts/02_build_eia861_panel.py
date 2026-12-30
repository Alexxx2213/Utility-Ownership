"""Step 2. One row per electric utility, state and year, 2001-2025, from the EIA-861 tables.

In:  data/raw/pudl/core_eia861__yearly_*.parquet
Out: build/panel_eia861.parquet
"""
import pandas as pd
from common import BUILD, KEY, pudl

s = pudl("core_eia861__yearly_sales")
s = s[s.year.between(2001, 2025)].copy()
# bundled = energy and delivery; delivery_only = wires service; energy_only = energy sold over another company's wires
s["bucket"] = "energy_only"
s.loc[(s.service_type == "bundled") & (s.business_model == "retail"), "bucket"] = "bundled"
s.loc[s.service_type == "delivery", "bucket"] = "delivery_only"


def by_bucket(d, prefix):
    g = d.groupby(KEY + ["bucket"])[["customers", "sales_mwh", "sales_revenue"]].sum(min_count=1).unstack("bucket")
    g.columns = [f"{prefix}{m.replace('sales_revenue', 'revenue_usd').replace('sales_mwh', 'mwh')}_{b}" for m, b in g.columns]
    return g


panel = by_bucket(s, "").join(by_bucket(s[s.customer_class == "residential"], "res_"), how="left").reset_index()
for m in ("customers", "mwh", "revenue_usd"):
    for p in ("", "res_"):
        cols = [c for c in (f"{p}{m}_bundled", f"{p}{m}_delivery_only") if c in panel]
        panel[f"{p}{m}_distribution"] = panel[cols].sum(axis=1, min_count=1)
panel["avg_price_bundled_cents_kwh"] = 100 * panel.revenue_usd_bundled / (panel.mwh_bundled * 1000)
panel["res_avg_price_bundled_cents_kwh"] = 100 * panel.res_revenue_usd_bundled / (panel.res_mwh_bundled * 1000)

join = lambda x: ";".join(sorted(set(x.dropna())))
d = s.sort_values("customers", ascending=False).groupby(KEY).agg(
    utility_name_eia=("utility_name_eia", "first"), entity_type=("entity_type", "first"),
    short_form=("short_form", "max"), ba_codes=("balancing_authority_code_eia", join))
panel = panel.merge(d.reset_index(), on=KEY, how="left")

# NERC region and activity flags (2007 on)
m = pudl("core_eia861__yearly_utility_data_misc").groupby(KEY).agg(
    nerc_region=("nerc_region", "first"), distribution_activity=("distribution_activity", "max"),
    transmission_activity=("transmission_activity", "max"), generation_activity=("generation_activity", "max")).reset_index()
panel = panel.merge(m, on=KEY, how="left")

# Reliability (2013 on). The IEEE 1366 standard is used where a utility reports two standards.
names = {"saidi_w_major_event_days_minutes": "saidi_w_med", "saidi_wo_major_event_days_minutes": "saidi_wo_med",
         "saifi_w_major_event_days_customers": "saifi_w_med", "saifi_wo_major_event_days_customers": "saifi_wo_med",
         "caidi_w_major_event_days_minutes": "caidi_w_med", "caidi_wo_major_event_days_minutes": "caidi_wo_med",
         "customers": "reliability_customers", "outages_recorded_automatically": "outages_recorded_automatically"}
r = pudl("core_eia861__yearly_reliability").rename(columns=names)
r = r[r[["saidi_w_med", "saidi_wo_med", "saifi_w_med", "saifi_wo_med"]].notna().any(axis=1)].copy()
r["order"] = (r.standard == "ieee_standard").map({True: 0, False: 1})
r = r.sort_values(KEY + ["order"]).drop_duplicates(KEY)
r["reliability_standard"] = r.standard.astype(str)
panel = panel.merge(r[KEY + list(names.values()) + ["reliability_standard"]], on=KEY, how="left")

# Small utilities on the short form (2012 on): totals only, treated as bundled
f = pudl("core_eia861__yearly_short_form").groupby(KEY).agg(
    utility_name_eia=("utility_name_eia", "first"), customers_bundled=("customers", "sum"), mwh_bundled=("sales_mwh", "sum"),
    revenue_usd_bundled=("sales_revenue", "sum"), ba_codes=("balancing_authority_code_eia", join)).reset_index()
f = f.merge(panel[KEY], on=KEY, how="left", indicator=True)
f = f[f._merge == "left_only"].drop(columns="_merge")
for c in ("customers", "mwh", "revenue_usd"):
    f[f"{c}_distribution"] = f[f"{c}_bundled"]
f["avg_price_bundled_cents_kwh"] = 100 * f.revenue_usd_bundled / (f.mwh_bundled * 1000)
f["short_form"] = True
f["entity_type"] = f.utility_id_eia.map(s.dropna(subset=["entity_type"]).sort_values("year").groupby("utility_id_eia").entity_type.last())
panel = pd.concat([panel, f.merge(m, on=KEY, how="left")], ignore_index=True)
panel["short_form"] = panel.short_form.fillna(False).astype(bool)
panel["eia_adjustment_row"] = panel.utility_id_eia == 99999     # EIA's estimate for utilities that did not respond

blocks = [f"{p}{m}_{b}" for p, bs in (("", ("distribution", "bundled", "delivery_only", "energy_only")), ("res_", ("distribution", "bundled", "delivery_only")))
          for b in bs for m in ("customers", "mwh", "revenue_usd")]
order = (KEY + ["utility_name_eia", "entity_type", "short_form", "eia_adjustment_row", "nerc_region", "ba_codes",
                "distribution_activity", "transmission_activity", "generation_activity"]
         + blocks[:12] + ["avg_price_bundled_cents_kwh"] + blocks[12:] + ["res_avg_price_bundled_cents_kwh", "reliability_standard",
         "reliability_customers", "saidi_w_med", "saidi_wo_med", "saifi_w_med", "saifi_wo_med", "caidi_w_med", "caidi_wo_med",
         "outages_recorded_automatically"])
panel = panel[order].sort_values(KEY).reset_index(drop=True)
assert not panel.duplicated(KEY).any()
panel.to_parquet(BUILD / "panel_eia861.parquet", index=False)
print("EIA-861 panel:", panel.shape)
