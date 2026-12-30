"""Step 5. State electricity reform and generation owned by utilities.

  a. How much of its own load each utility can supply from plants it owns (EIA-860 ownership, EIA-923 generation).
  b. Retail choice and generation policy by state and year, from the hand-coded tables, rules in force on July 1.
  c. Whether the customers of each utility can choose their supplier.

In:  build/panel_eia861.parquet, build/panel_with_parents.parquet, data/raw/pudl/out_eia__yearly_generators.parquet,
     core_eia860__scd_ownership.parquet, data/coding/state_*.csv, utility_choice_exceptions.csv, plant_owner_ids.csv
Out: build/state_reform.csv, build/panel_with_reform.parquet
"""
import numpy as np
import pandas as pd
from common import BUILD, KEY, coding, pudl

TERRITORIES = ["AS", "GU", "PR", "VI"]
number = lambda s: pd.to_numeric(s).astype(float)

# ---------------------------------------------------------------- a. generation owned by each utility
g = pudl("out_eia__yearly_generators", ["plant_id_eia", "generator_id", "report_date", "utility_id_eia", "state", "operational_status",
                                        "capacity_mw", "energy_source_code_1", "prime_mover_code", "net_generation_mwh"])
g = g[g.year.between(2001, 2025)]
g["capacity_mw"], g["net_generation_mwh"] = number(g.capacity_mw), number(g.net_generation_mwh)
g = g[(g.operational_status == "existing") | (g.net_generation_mwh.fillna(0) > 0)]
g["mw"] = g.capacity_mw.where(g.operational_status == "existing", 0).fillna(0)
g["mwh"] = g.net_generation_mwh.clip(lower=0).fillna(0)
g["state"] = g.state.astype(object).where(g.state.notna(), None)
# storage is left out; a missing fuel code is taken from another year of the same generator
code = g.energy_source_code_1.astype(object)
unknown = code.isna() | (code == "OTH")
known = g[~unknown].sort_values("year").groupby(["plant_id_eia", "generator_id"]).energy_source_code_1.first()
other_year = known.reindex(pd.MultiIndex.from_frame(g[["plant_id_eia", "generator_id"]])).to_numpy(object)
code = code.where(~unknown, pd.Series(other_year, index=g.index))
g = g[~((code == "MWH").fillna(False) | g.prime_mover_code.isin(["PS", "BA", "FW", "CE"]).fillna(False))]

K = ["plant_id_eia", "generator_id", "year"]
o = pudl("core_eia860__scd_ownership")[K + ["owner_utility_id_eia", "fraction_owned"]].copy()
o["fraction_owned"] = number(o.fraction_owned).fillna(0)
total = o.groupby(K).fraction_owned.transform("sum")
o = o[total > 0]
o["fraction_owned"] = np.where(total[o.index] > 1, o.fraction_owned / total[o.index], o.fraction_owned)
m = g.merge(o, on=K, how="left")
listed = m.owner_utility_id_eia.notna()
m["owner"] = m.owner_utility_id_eia.where(listed, m.utility_id_eia)
m["share"] = m.fraction_owned.where(listed, 1.0).astype(float)
rest = m[listed].groupby(K).agg(share=("share", "sum"), owner=("utility_id_eia", "first"), mw=("mw", "first"), mwh=("mwh", "first"),
                                state=("state", "first")).reset_index()
rest = rest[rest.share < 0.98].assign(share=lambda x: 1 - x.share)      # shares not reported go to the operator
m = pd.concat([m, rest], ignore_index=True)
m["mw"], m["mwh"] = m.mw * m.share, m.mwh * m.share
m = m.dropna(subset=["owner"]).astype({"owner": "int64"})
for r in coding("plant_owner_ids.csv").astype(int).itertuples():        # the same company under two EIA IDs
    m.loc[m.owner.eq(r.owner_id_eia860) & m.year.between(r.first_year, r.last_year), "owner"] = r.utility_id_eia
m.loc[m.owner.eq(13781) & m.state.eq("WI"), "owner"] = 13780            # NSP-Wisconsin plants filed under NSP-Minnesota
m.loc[m.owner.eq(15477) & m.plant_id_eia.isin([3118, 3136, 3166, 6522]), "owner"] = -15477  # moved from PSE&G to PSEG Power in 2000

owned = m.groupby(["owner", "year"])[["mwh", "mw"]].sum().rename_axis(["utility_id_eia", "year"]).reset_index()
in_state = m.groupby(["owner", "state", "year"]).mwh.sum().rename("own_gen_mwh_in_state").rename_axis(KEY).reset_index()
state_gen = g.groupby(["state", "year"]).mwh.sum().rename("state_gen_mwh").reset_index()
p = pd.read_parquet(BUILD / "panel_eia861.parquet")
own = p[KEY].copy()
load = p[~p.eia_adjustment_row].assign(load=lambda x: x.mwh_distribution.astype(float).fillna(0)).groupby(["utility_id_eia", "year"]).load.sum()
own = own.merge(load.reset_index(), on=["utility_id_eia", "year"], how="left").merge(owned, on=["utility_id_eia", "year"], how="left")
own = own.merge(in_state, on=KEY, how="left")
own[["mwh", "mw", "own_gen_mwh_in_state"]] = own[["mwh", "mw", "own_gen_mwh_in_state"]].fillna(0)
# generation by plant is incomplete in 2001-2002: use capacity and the utility's capacity factor of 2003-2005
cf = owned[owned.year.between(2003, 2005)].groupby("utility_id_eia")[["mwh", "mw"]].sum()
cf = (cf.mwh / (cf.mw * 8760).where(cf.mw > 0)).clip(upper=1)
estimate = own.mw * 8760 * own.utility_id_eia.map(cf).fillna(0.45)
own["self_supply_ratio"] = np.where(own.year <= 2002, estimate, own.mwh) / own.load.where(own.load > 0)

# ---------------------------------------------------------------- b. state and year
P = pd.read_parquet(BUILD / "panel_with_parents.parquet")
states = [s for s in sorted(P.state.dropna().unique()) if s not in TERRITORIES]
S = pd.MultiIndex.from_product([states, range(2001, 2026)], names=["state", "year"]).to_frame(index=False)
S["choice_status"], S["choice_res"], S["choice_nonres"] = "none", 0, 0
for r in coding("state_retail_choice.csv").itertuples():
    rows = S.state.eq(r.state) & S.year.between(int(r.first_year), int(r.last_year))
    S.loc[rows, ["choice_status", "choice_res", "choice_nonres"]] = [r.choice_status, int(r.choice_res), int(r.choice_nonres)]
S["choice_full"] = S.choice_status.eq("full").astype(int)
S["choice_any"] = S.choice_status.isin(["full", "limited"]).astype(int)
S["ever_enacted"] = S.state.isin(coding("state_reform_laws.csv").state).astype(int)
S["cca_active"] = (S.state.eq("CA") & S.year.ge(2010)).astype(int)
policy = coding("state_generation_policy.csv").set_index("state").gen_policy
S["gen_policy"] = S.state.map(policy).fillna("none found")

D = P[~P.eia_adjustment_row & P.state.isin(states)]
x = D.groupby(["state", "year"])[["mwh_bundled", "mwh_energy_only"]].sum()
S = S.merge((100 * x.mwh_energy_only / (x.mwh_bundled + x.mwh_energy_only)).rename("nonutility_supply_pct").reset_index(), how="left")
I = D[D.entity_type.eq("Investor Owned")].merge(own[KEY + ["own_gen_mwh_in_state", "self_supply_ratio"]], on=KEY, how="left")
v = I[I.self_supply_ratio.notna() & I.mwh_distribution.gt(0)].copy()
v["supplied"] = v.self_supply_ratio.clip(0, 1) * v.mwh_distribution
i = I.groupby(["state", "year"]).agg(own=("own_gen_mwh_in_state", "sum"), total=("mwh_distribution", "sum")).reset_index()
i = i.merge(v.groupby(["state", "year"]).agg(supplied=("supplied", "sum"), covered=("mwh_distribution", "sum")).reset_index(), how="left")
i = i.merge(state_gen, how="left")
i["iou_self_supply_coverage_pct"] = (100 * i.covered / i.total.where(i.total > 0)).round(1)
i["iou_self_supply_pct"] = (100 * i.supplied / i.covered).mask(i.state.eq("TX"))     # Texas wires MWh are missing in most years
i["iou_own_gen_pct_of_state_gen"] = 100 * i.own / i.state_gen_mwh
S = S.merge(i[["state", "year", "iou_self_supply_pct", "iou_self_supply_coverage_pct", "iou_own_gen_pct_of_state_gen"]], how="left")
s = S.iou_self_supply_pct
S["iou_own_gen_level"] = np.select([s.isna(), s >= 100 / 3, s >= 10], ["not available", "high", "middle"], "low")
share = ["nonutility_supply_pct", "iou_self_supply_pct", "iou_own_gen_pct_of_state_gen"]
S[share] = S[share].round(2)
assert len(S) == 51 * 25
S.to_csv(BUILD / "state_reform.csv", index=False)

# ---------------------------------------------------------------- c. can the customers of this utility choose?
J = P.merge(S.rename(columns={c: "state_" + c for c in S if c not in ("state", "year")}), on=["state", "year"], how="left")
ex = coding("utility_choice_exceptions.csv")
group = {t: set(zip(d.state, d.utility_id_eia.astype(int))) for t, d in ex.groupby("type")}
key = list(zip(J.state, J.utility_id_eia))
iou = J.entity_type.eq("Investor Owned").fillna(False).to_numpy(bool)
no_choice = J.state_choice_any.eq(0).to_numpy(bool)
delivers = J.mwh_delivery_only.fillna(0).gt(0).to_numpy(bool)
wires = J.mwh_distribution.fillna(0).gt(0).to_numpy(bool) | J.customers_distribution.fillna(0).gt(0).to_numpy(bool)
lubbock = (J.state.eq("TX") & J.utility_name_eia.str.contains("Lubbock", na=False) & J.year.ge(2024)).to_numpy(bool)
exempt, unclear = (np.array([k in group[t] for k in key]) for t in ("exempt", "unclear"))
cases = [~wires, no_choice, lubbock, iou & exempt, iou & unclear, iou, delivers]
J["utility_choice_applies"] = pd.array(np.select(cases, [np.nan, 0, 1, 0, np.nan, 1, 1], np.nan), dtype="Float64").astype("Int64")
J["utility_choice_basis"] = np.select(cases, ["no wires customers", "no choice in state", "ERCOT notice 2024", "exempt utility", "unclear",
                                              "state rule for IOUs", "observed delivery-only sales"], "public or co-op, not determined")
ever = {k for k, x in zip(key, delivers) if x}
J["utility_ever_delivery_only"] = [k in ever for k in key]
J["utility_choice_full"] = J.utility_choice_applies * J.state_choice_full.astype("Int64")
J.to_parquet(BUILD / "panel_with_reform.parquet", index=False)
print("State reform table:", S.shape, "| states with full retail choice in 2025:", int(S[S.year.eq(2025)].choice_full.sum()))
