"""Step 11. Adds the owner of each gas company, then the foreign shares and the deals that can be studied.

  Owner = who owned the company on December 31. A company with no known owner counts as not foreign in the shares.
  system_id joins the old and new EIA IDs of the same company into one series.
  Shares use residential, commercial and industrial customers, sales plus transport.

In:  build/gas_companies.parquet, national_deal_list/national_deal_list.csv,
     data/coding/gas_owner_spells.csv, gas_deal_ids.csv, gas_id_links.csv, gas_duplicate_customer_rows.csv, gas_duplicate_rows.csv
Out: build/gas_panel.parquet, gas_foreign_share_by_state_year.csv, gas_deals_and_data.csv, gas_never_sold.csv
"""
import numpy as np
import pandas as pd
from common import BUILD, ROOT, coding

p = pd.read_parquet(BUILD / "gas_companies.parquet")
LAST = int(p.year.max())

# ---------------------------------------------------------------- one series per company
link = {r.old_id: r.new_id for r in coding("gas_id_links.csv").itertuples()}


def newest(i):
    while i in link:
        i = link[i]
    return i


p.insert(3, "system_id", p.operator_id_eia.map(newest))
twice = {(r.operator_id_eia, int(r.year)) for f in ("gas_duplicate_customer_rows.csv", "gas_duplicate_rows.csv") for r in coding(f).itertuples()}
p["duplicate_customers"] = ["Y" if k in twice else "" for k in zip(p.operator_id_eia, p.year)]

# ---------------------------------------------------------------- owners
s = coding("gas_owner_spells.csv")
rows = [(r.operator_id_eia, y, r.owner, r.owner_country, r.foreign_controlled, r.note)
        for r in s.itertuples() for y in range(int(r.first_year), int(r.last_year) + 1)]
o = pd.DataFrame(rows, columns=["operator_id_eia", "year", "owner", "owner_country", "foreign_controlled", "owner_note"])
p = p.merge(o, on=["operator_id_eia", "year"], how="left", validate="one_to_one")
for c in ("owner", "owner_country", "foreign_controlled", "owner_note"):
    p[c] = p[c].fillna("")
p.to_parquet(BUILD / "gas_panel.parquet", index=False)

# ---------------------------------------------------------------- foreign shares
q = p[p.duplicate_customers.eq("")].copy()
q["customers"] = q[["customers_residential", "customers_commercial", "customers_industrial"]].sum(axis=1)
q["foreign_customers"] = q.customers.where(q.foreign_controlled.eq("Y"), 0)
t = pd.concat([q, q.assign(state="US")]).groupby(["state", "year"], as_index=False)[["customers", "foreign_customers"]].sum()
t["foreign_share_pct"] = (100 * t.foreign_customers / t.customers.where(t.customers > 0)).round(2)
t[["customers", "foreign_customers"]] = t[["customers", "foreign_customers"]].astype(int)
t.to_csv(BUILD / "gas_foreign_share_by_state_year.csv", index=False)

# ---------------------------------------------------------------- deals: years of residential price before and after
ok = p[p.price_residential_flag.eq("ok")]
price_years = ok.groupby("system_id").year.agg(lambda x: set(x)).to_dict()
ids = coding("gas_deal_ids.csv").groupby("deal_id").operator_id_eia.agg(list).to_dict()
d = pd.read_csv(ROOT / "national_deal_list" / "national_deal_list.csv", dtype=str, keep_default_na=False)
d["year"] = pd.to_numeric(d.year, errors="coerce")
d = d[d.scope.eq("core") & d.year.between(2001, 2025) & (d.sector.str.contains("gas") | d.deal_id.isin(ids))]
out = []
for r in d.itertuples():
    y, mine = int(r.year), ids.get(r.deal_id, [])
    n = [(sum(x < y for x in v), sum(x > y for x in v)) for v in (price_years.get(i, set()) for i in sorted({newest(i) for i in mine}))]
    before, after = max(n, key=lambda k: (min(k), sum(k)), default=(0, 0))      # the company with the most years on its shorter side
    out.append((r.deal_id, y, r.utility, r.direction, "; ".join(mine), before, after, "Y" if min(before, after) >= 3 else "N"))
out = pd.DataFrame(out, columns=["deal_id", "year", "utility", "direction", "operator_ids_eia", "price_years_before", "price_years_after", "price_usable"])
out.to_csv(BUILD / "gas_deals_and_data.csv", index=False)

# ---------------------------------------------------------------- companies with one US owner in every year
COOPERATIVES = "C&T|CoServ"
s["system_id"] = s.operator_id_eia.map(newest)
owners = s.groupby("system_id").owner.agg(set).to_dict()        # includes sales after the last year of data
size = q[q.year.eq(LAST)].groupby("system_id").customers.sum()
never = []
for i, g in p[p.customers.gt(0)].groupby("system_id"):
    years = len(price_years.get(i, ()))
    if len(owners.get(i, ())) == 1 and g.owner.ne("").all() and g.owner_country.eq("US").all() and years >= 20 and size.get(i, 0) >= 10000:
        if not g.owner.str.contains(COOPERATIVES).any():
            new = g.sort_values("year").iloc[-1]
            never.append((i, new.state, new.company_name, new.owner, int(size[i]), years))
never = pd.DataFrame(never, columns=["system_id", "state", "company_name", "owner", f"customers_{LAST}", "price_years"])
never.to_csv(BUILD / "gas_never_sold.csv", index=False)

# ---------------------------------------------------------------- summary
us = t[t.state.eq("US")].set_index("year").foreign_share_pct
print("Gas panel:", p.shape, "| customers with a known owner,", LAST, ":", round(100 * q[q.year.eq(LAST) & q.owner.ne("")].customers.sum() / q[q.year.eq(LAST)].customers.sum(), 1), "percent")
print("US, percent of gas customers with a foreign-controlled company:", us[us.index.isin([2001, 2007, 2010, 2015, 2018, 2022, 2023, 2024, 2025])].to_dict())
f = out.direction.str.contains("F")
print("deals with 3+ years of price before and after: foreign-involved", (f & out.price_usable.eq("Y")).sum(), "of", f.sum(), "| between US owners", (~f & out.price_usable.eq("Y")).sum(), "of", (~f).sum())
print("never sold:", len(never))
