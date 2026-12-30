"""Step 9. Share of customers served by foreign-controlled utilities, by area and year. Ownership as of December 31.

  Electric: US, every state, New England, and PJM. PJM = utilities that report the PJM balancing authority in any year from 2013,
  used for all years, plus five utilities that left the data before 2013.
  PJM only: customers in areas where a foreign investor owns a minority stake, including stakes in transmission companies.
  Gas: whole states, EIA-176 customers, for New England, New York and the PJM states (hand-coded owners). Data end in 2024.

In:  build/eia861_panel.parquet, data/raw/pudl/core_eia176__yearly_gas_disposition_by_consumer.parquet,
     data/coding/pjm_*.csv, gas_*.csv
Out: build/foreign_shares.csv, build/pjm_ownership_by_year.csv
"""
import pandas as pd
from common import BUILD, coding, last, pudl

NEW_ENGLAND = ["CT", "MA", "ME", "NH", "RI", "VT"]
PJM_WHOLE = ["DC", "DE", "MD", "NJ", "OH", "PA", "VA", "WV"]        # almost entirely inside PJM
PJM_PART = ["IL", "IN", "KY", "MI", "NC", "TN"]                     # only some utilities inside PJM


def shares(d, sector, area):
    t = d.groupby("year")[["customers", "foreign"]].sum()
    return pd.DataFrame({"sector": sector, "area": area, "total_customers": t.customers.round().astype(int),
                         "foreign_control_customers": t.foreign.round().astype(int),
                         "foreign_control_pct": (100 * t.foreign / t.customers).round(2)}).reset_index()


# ---------------------------------------------------------------- electric
p = pd.read_parquet(BUILD / "eia861_panel.parquet", columns=["utility_id_eia", "state", "year", "ba_codes", "customers_distribution_clean", "parent_foreign_control"])
p["customers"] = p.customers_distribution_clean.fillna(0)
p = p[p.customers > 0]
p["foreign"] = p.customers.where(p.parent_foreign_control.eq("Y").fillna(False).astype(bool), 0)
out = [shares(p, "electric", "US"), shares(p[p.state.isin(NEW_ENGLAND)], "electric", "New England")]
out += [shares(d, "electric", s) for s, d in p.groupby("state")]

j = p[p.state.isin(PJM_WHOLE + PJM_PART)].copy()
key = pd.MultiIndex.from_frame(j[["utility_id_eia", "state"]])
inside = set(key[(j.ba_codes.fillna("").str.contains("PJM") & j.year.ge(2013)).to_numpy(bool)])
inside |= {(int(r.utility_id_eia), r.state) for r in coding("pjm_extra_utilities.csv").itertuples()}
j = j[[k in inside for k in key]]
out.append(shares(j, "electric", "PJM"))

j["minority"] = 0.0
before = j[j.year.eq(2023)].groupby("utility_id_eia").customers.sum()
# FirstEnergy Pennsylvania (from 2024) = Met-Ed, Penelec, Penn Power and West Penn Power; the stake covers the first three
part = before[[12390, 14711, 14716]].sum() / before[[12390, 14711, 14716, 20387]].sum()
for r in coding("pjm_minority_stakes.csv").itertuples():
    rows = j.utility_id_eia.eq(int(r.utility_id_eia)) & j.year.between(int(r.first_year), last(r.last_year))
    j.loc[rows, "minority"] = j.customers[rows] * (float(r.pct_of_customers_affected) / 100 if r.pct_of_customers_affected else part)
y = j.groupby("year")[["customers", "foreign", "minority"]].sum()
pjm = pd.DataFrame({"electric_customers": y.customers.astype(int), "foreign_control_pct": (100 * y.foreign / y.customers).round(2),
                    "foreign_minority_stake_pct": (100 * y.minority / y.customers).round(2)}).reset_index()

# ---------------------------------------------------------------- gas
g = pudl("core_eia176__yearly_gas_disposition_by_consumer")
g = g[g.report_year.ge(2001) & g.operating_state.isin(NEW_ENGLAND + ["NY"] + PJM_WHOLE)]
g = g.groupby(["report_year", "operating_state", "operator_id_eia"], as_index=False).consumers.sum()
g.columns = ["year", "state", "operator_id_eia", "customers"]
double = {(r.operator_id_eia, int(r.year)) for r in coding("gas_duplicate_rows.csv").itertuples()}
g = g[[k not in double for k in zip(g.operator_id_eia, g.year)]]
g["customers"] = g.customers.fillna(0).astype(float)
g["foreign"] = 0.0
for r in coding("gas_foreign_control.csv").itertuples():
    rows = g.operator_id_eia.eq(r.operator_id_eia) & g.year.between(int(r.first_year), last(r.last_year))
    g.loc[rows, "foreign"] = g.customers[rows]
out += [shares(g[g.state.isin(NEW_ENGLAND)], "gas", "New England"), shares(g[g.state.isin(PJM_WHOLE)], "gas", "PJM states (7 and DC)")]
out += [shares(d, "gas", s) for s, d in g.groupby("state")]
out = pd.concat(out)[["sector", "area", "year", "total_customers", "foreign_control_customers", "foreign_control_pct"]]
out.to_csv(BUILD / "foreign_shares.csv", index=False)
gas = out[out.sector.eq("gas") & out.area.str.startswith("PJM")].set_index("year").foreign_control_pct
pjm["gas_foreign_control_pct"] = pjm.year.map(gas)
pjm.to_csv(BUILD / "pjm_ownership_by_year.csv", index=False)

print("Percent of electric customers with a foreign-controlled utility")
wide = out[out.sector.eq("electric")].pivot(index="year", columns="area", values="foreign_control_pct")
print(wide.loc[[2001, 2008, 2015, 2022, 2025], ["US", "New England", "NY", "PJM"] + NEW_ENGLAND].to_string())
print("\nPJM, percent of customers")
print(pjm[pjm.year.ge(2020)].to_string(index=False))
