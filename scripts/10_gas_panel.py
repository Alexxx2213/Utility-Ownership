"""Step 10. Gas companies: one row per company, state and year, from EIA-176.

  Sales     = customers who buy the gas itself from the company.
  Transport = customers who buy gas from another supplier; the company only delivers it.
  Customers are sales plus transport. Average prices use sales only, because transport revenue does not include the gas.
  Prices outside a plausible range and large jumps in customers are flagged, not deleted.

In:  data/raw/pudl/core_eia176__yearly_gas_disposition_by_consumer.parquet,
     data/raw/eia176/eia176_company_names_2003_2024.csv
Out: build/gas_companies.parquet
"""
import numpy as np
import pandas as pd
from common import BUILD, RAW, pudl

CLASSES = ["residential", "commercial", "industrial", "electric_power", "vehicle_fuel", "other"]
# plausible average price, dollars per thousand cubic feet
RANGE = {"residential": (2, 50), "commercial": (2, 50), "industrial": (1, 50)}
HAWAII, HAWAII_HIGH = "17615001HI", 60      # Hawaii Gas makes its gas from oil; its real residential prices are 45 to 58
KEY = ["operator_id_eia", "state", "year"]

g = pudl("core_eia176__yearly_gas_disposition_by_consumer")
g = g.rename(columns={"report_year": "year", "operating_state": "state", "consumers": "customers"})
g["year"] = g.year.astype(int)
for c in ("operator_id_eia", "state", "customer_class", "revenue_class"):
    g[c] = g[c].astype(str)
assert not g.duplicated(KEY + ["customer_class", "revenue_class"]).any()
assert set(g.customer_class) <= set(CLASSES) and set(g.revenue_class) == {"sales", "transport"}

p = g[KEY].drop_duplicates().set_index(KEY).sort_index()
for v in ("customers", "volume_mcf", "revenue"):
    g[v] = g[v].astype(float)
    w = g.pivot(index=KEY, columns=["revenue_class", "customer_class"], values=v)
    for k in ("sales", "transport"):
        for c in CLASSES:
            p[f"{v}_{k}_{c}"] = w[(k, c)] if (k, c) in w else np.nan
        p[f"{v}_{k}"] = p[[f"{v}_{k}_{c}" for c in CLASSES]].sum(axis=1, min_count=1)
    if v != "revenue":
        for c in CLASSES:
            p[f"{v}_{c}"] = p[[f"{v}_sales_{c}", f"{v}_transport_{c}"]].sum(axis=1, min_count=1)
        p[v] = p[[f"{v}_{c}" for c in CLASSES]].sum(axis=1, min_count=1)

for c, (low, high) in RANGE.items():
    price = p[f"revenue_sales_{c}"] / p[f"volume_mcf_sales_{c}"].where(p[f"volume_mcf_sales_{c}"] > 0)
    p[f"price_{c}"] = price
    if c == "residential":
        high = np.where(p.index.get_level_values("operator_id_eia") == HAWAII, HAWAII_HIGH, high)
    p[f"price_{c}_flag"] = np.where(price.isna(), "", np.where(price.between(low, high), "ok", "outside range"))
p["transport_share_of_volume"] = p.volume_mcf_transport.fillna(0) / p.volume_mcf.where(p.volume_mcf > 0)

p = p.reset_index()
before = p[KEY + ["customers"]].assign(year=p.year + 1).rename(columns={"customers": "before"})
b = p.merge(before, on=KEY, how="left").before
first = p.groupby(["operator_id_eia", "state"]).year.transform("min")
jump = (b >= 1000) & ((p.customers / b > 1.3) | (p.customers.fillna(0) / b < 0.7))
missing = p.customers.fillna(0).eq(0) & p.volume_mcf.gt(0)
p["customers_flag"] = np.select([missing, b.isna() & p.year.gt(first), jump], ["count missing", "no value the year before", "changed by over 30%"], "")
names = pd.read_csv(RAW / "eia176" / "eia176_company_names_2003_2024.csv", dtype=str).set_index("operator_id_eia").company_name
p.insert(3, "company_name", p.operator_id_eia.map(names))
p = p.sort_values(KEY, ignore_index=True)
p.to_parquet(BUILD / "gas_companies.parquet", index=False)

print("Gas companies:", p.shape, "|", p.year.min(), "to", p.year.max(), "| companies:", p.operator_id_eia.nunique())
print("residential customers, millions:", (p.groupby("year").customers_residential.sum() / 1e6).round(1).iloc[[0, 10, -2, -1]].to_dict())
for c in RANGE:
    print(f"price_{c}:", p[f"price_{c}_flag"].value_counts().to_dict())
print("customers_flag:", p.customers_flag.value_counts().to_dict(), "| without a name:", int(p.drop_duplicates("operator_id_eia").company_name.isna().sum()))
