"""Step 4. Add the Texas wires companies and the parent companies to the panel.

2020-2025: customers, MWh and revenue from the Delivery_Companies sheets.
2013-2019: customer counts only, from the Reliability sheets.
2002-2012: these companies report no customer counts, so the cells stay empty. In 2002-2003 EIA counts the
customers under the retail companies.

In:  build/panel_eia861.parquet, texas_delivery.csv, texas_reliability.csv, parents_by_eia_id.csv
Out: build/panel_with_parents.parquet
"""
import pandas as pd
from common import BUILD, KEY

NAMES = {44372: "Oncor Electric Delivery Company LLC", 8901: "CenterPoint Energy", 3278: "AEP Texas Central Company",
         20404: "AEP Texas North Company", 40051: "Texas-New Mexico Power Co"}
p = pd.read_parquet(BUILD / "panel_eia861.parquet")
types = p.dtypes
p = p.astype(object).where(p.notna(), None)
p["customers_source"] = "EIA-861 sales tables (PUDL)"
delivery = pd.read_csv(BUILD / "texas_delivery.csv")
outages = pd.read_csv(BUILD / "texas_reliability.csv")
outages["h"], outages["v"] = outages.header.str.lower(), pd.to_numeric(outages.value, errors="coerce")


def reliability(u, year):
    """Outage indices of one company and year; the IEEE standard is used first."""
    q = outages[outages.utility_id_eia.eq(u) & outages.year.eq(year)].sort_values("col")
    for start, name in (("ieee", "ieee_standard"), ("other", "other_standard")):
        a = q[q.h.str.startswith(start) & q.v.notna()]
        old_layout = year <= 2023 and not a.h.str.contains("all events").any()

        def get(index, with_major_events):
            if old_layout:
                x = a[a.h.str.contains(index) & ~a.h.str.contains("los") & a.h.str.contains("with med" if with_major_events else "without med")]
            else:
                x = a[a.h.str.contains(index) & a.h.str.contains("all events" if with_major_events else "without major")]
            return x.v.iloc[0] if len(x) else None

        s1, s0, f1, f0 = get("saidi", True), get("saidi", False), get("saifi", True), get("saifi", False)
        if any(x is not None for x in (s1, s0, f1, f0)):
            n = a[a.h.str.contains("number of customers")].v
            return dict(reliability_standard=name, saidi_w_med=s1, saidi_wo_med=s0, saifi_w_med=f1, saifi_wo_med=f0,
                        caidi_w_med=s1 / f1 if s1 and f1 else None, caidi_wo_med=s0 / f0 if s0 and f0 else None,
                        reliability_customers=n.iloc[0] if len(n) else None)
    return {}


row_of = {k: i for i, k in zip(p.index, p[KEY].itertuples(index=False, name=None))}
zero = lambda x: 0 if x is None or pd.isna(x) else x
new, updated = [], 0


def put(u, year, values, name):
    global updated
    i = row_of.get((u, "TX", year))
    if i is None:
        new.append(dict(utility_id_eia=u, state="TX", year=year, utility_name_eia=name, entity_type="Investor Owned",
                        short_form=False, eia_adjustment_row=False, ba_codes="ERCO", **values))
        return
    for c, v in values.items():
        if v is not None:
            p.at[i, c] = v
    updated += 1


for u, name in NAMES.items():
    for year in range(2013, 2020):
        v = reliability(u, year)
        n = v["reliability_customers"]
        put(u, year, {**v, "customers_delivery_only": n, "customers_distribution": n,
                      "customers_source": "EIA-861 reliability sheet, raw file (customer count only)"}, name)
for t in delivery.itertuples():
    i = row_of.get((t.utility_id_eia, "TX", t.year))
    v = dict(customers_delivery_only=t.cust, mwh_delivery_only=t.mwh, revenue_usd_delivery_only=t.rev,
             res_customers_delivery_only=t.res_cust, res_mwh_delivery_only=t.res_mwh, res_revenue_usd_delivery_only=t.res_rev)
    assert i is None or zero(p.at[i, "customers_delivery_only"]) == 0
    for m in ("customers", "mwh", "revenue_usd"):
        for pre in ("", "res_"):
            v[f"{pre}{m}_distribution"] = (zero(p.at[i, f"{pre}{m}_bundled"]) if i is not None else 0) + v[f"{pre}{m}_delivery_only"]
    v["customers_source"] = "EIA-861 Delivery_Companies sheet, raw file" + (" + sales tables" if i is not None else "")
    if t.utility_id_eia in NAMES:
        v.update(reliability(t.utility_id_eia, t.year))
    put(t.utility_id_eia, t.year, v, t.name)

q = pd.concat([p, pd.DataFrame(new)], ignore_index=True)
for c in types.index:
    x = q[c].astype(object).where(q[c].notna(), None)
    q[c] = pd.to_numeric(x).astype(types[c]) if str(types[c]) in ("Int64", "float64", "int32", "int64") else x.astype(types[c])
q = q.sort_values(["state", "utility_id_eia", "year"]).reset_index(drop=True)
parents = pd.read_csv(BUILD / "parents_by_eia_id.csv", dtype=str, keep_default_na=False, na_values=[""])
for c in ("utility_id_eia", "year"):
    parents[c] = parents[c].astype(int)
for c in ("utility_id_ferc1", "parent_ownership_pct", "parent_foreign_minority_pct"):
    parents[c] = pd.to_numeric(parents[c])
w = q.merge(parents, on=["utility_id_eia", "year"], how="left")
w["correction_note"] = w.correction_note.fillna("")
assert len(w) == len(q) and not w.duplicated(KEY).any()
w.to_parquet(BUILD / "panel_with_parents.parquet", index=False)
print("Panel with parents:", w.shape, "|", len(new), "Texas rows added,", updated, "filled in |", int(w.parent_ultimate_parent.notna().sum()), "rows with a parent")
