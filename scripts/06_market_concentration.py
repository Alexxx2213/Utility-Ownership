"""Step 6. How concentrated are retail supply and generation in each state and year?

HHI = sum of squared market shares in percent, 0 to 10,000. Companies with the same parent count as one.
  Retail: MWh sold to final customers (EIA-861), counted by the seller of the energy.
  Generation: capacity and output of power plants (EIA-860, EIA-923), split by ownership share, storage left out.

In:  data/raw/pudl/core_eia861__yearly_sales.parquet, out_eia__yearly_generators.parquet, core_eia860__scd_ownership.parquet,
     core_eia860__scd_utilities.parquet, data/coding/retail_seller_groups*.csv, generation_owner_*.csv,
     build/parents_by_eia_id.csv, build/state_reform.csv
Out: build/market_concentration.csv
"""
import re
import numpy as np
import pandas as pd
from common import BUILD, coding, pudl

NOT_IDENTIFIED = [99999, 88888]      # EIA codes for "adjustment" and "withheld"
parents = pd.read_csv(BUILD / "parents_by_eia_id.csv", dtype=str, keep_default_na=False)
PARENT = {(int(a), int(b)): c for a, b, c in zip(parents.utility_id_eia, parents.year, parents.parent_ultimate_parent) if c}
NO_GROUP = {"Member-owned cooperative", "Municipal/public utility"}
JOINT = "Utility JV (several utility owners)"
SAME_NAME = {"Westar Energy, Inc. (self/independent)": "Westar Energy", "TXU": "TXU / EFH", "Illinova / Dynegy": "Dynegy"}


def load_rules(name):
    """[(set of EIA IDs, name pattern or None, [(first year, group), ...])] in file order."""
    out = []
    for _, r in coding(name).groupby("rule", sort=False):
        ids = {int(x) for x in r.utility_ids_eia.iloc[0].split()}
        pattern = r.pattern.iloc[0]
        out.append((ids, re.compile(pattern) if pattern else None, sorted(zip(r.first_year.astype(int), r.group))))
    return out


def at(periods, year):
    """Group in force in a year, or None before the first one."""
    return next((g for y0, g in reversed(periods) if y0 <= year), None)


def hhi(q):
    q = q[q > 0]
    return float((100 * q / q.sum()).pow(2).sum()) if q.sum() > 0 else np.nan


# ================================================================ retail
s = pudl("core_eia861__yearly_sales")
wires = s[s.entity_type.eq("Investor Owned").fillna(False)][["utility_id_eia", "state", "year"]].drop_duplicates()
s = s[s.year.between(2001, 2025) & (s.service_type != "delivery")].astype({"utility_id_eia": int})
s["entity"] = s.entity_type.astype(object).where(s.entity_type.notna(), "NA")
s = s[s.entity != "Behind the Meter"].copy()
s["residential"] = s.customer_class.astype(str).eq("residential")
s["energy_only"] = s.service_type.astype(str).eq("energy")
s["utility_name_eia"] = s.utility_name_eia.astype(object).fillna("?").astype(str)


def kind(u, entity, energy_only):
    if u in NOT_IDENTIFIED:
        return "not identified"
    if u == 19728:                      # UNS Electric, filed as a marketer in 2003-04
        return "utility"
    if entity == "Community Choice Aggregator" or u in (56692, 59126):      # early IDs of the Marin and Sonoma aggregators
        return "cca"
    if "Power Marketer" in entity:
        return "competitive"
    if energy_only:
        return "competitive" if entity in ("Investor Owned", "Cooperative", "Unregulated", "Facility", "NA") else "public"
    return "onsite" if entity in ("Facility", "Unregulated") else "utility"


s["kind"] = [kind(*x) for x in zip(s.utility_id_eia, s.entity, s.energy_only)]
RETAIL = load_rules("retail_seller_groups.csv")
BY_ID = {int(u): sorted(zip(d.first_year.astype(int), d.group)) for u, d in coding("retail_seller_groups_by_id.csv").groupby("utility_id_eia")}
latest = s.sort_values("year").groupby("utility_id_eia").utility_name_eia.last()


def retail_group(u, name, year, kind):
    if u in NOT_IDENTIFIED:
        return "(not identified)"
    if kind == "competitive" or u == 13374:
        periods = BY_ID.get(u) or next((p for ids, _, p in RETAIL if u in ids), None) or next((p for _, rx, p in RETAIL if rx and rx.search(name)), None)
        if periods:
            return at(periods, year) or name
    parent = PARENT.get((u, year))
    return parent if parent and parent not in NO_GROUP else f"{latest[u]} [{u}]"


keys = s[["utility_id_eia", "utility_name_eia", "year", "kind"]].drop_duplicates()
keys["group"] = [retail_group(*k) for k in keys.itertuples(index=False)]
s = s.merge(keys, on=["utility_id_eia", "utility_name_eia", "year", "kind"])
s["customers"] = s.customers.astype(float)

# parents of the wires companies in each state: retailers with the same parent are affiliates
local = {}
for u, state, year in wires.itertuples(index=False):
    if (int(u), int(year)) in PARENT:
        local.setdefault((state, int(year)), set()).add(PARENT[int(u), int(year)])
for year in range(2001, 2026):          # Texas wires companies are not in the sales table
    z = local.setdefault(("TX", year), set())
    z.add("TNP Enterprises" if year <= 2004 else "PNM Resources (TXNM)")
    z |= {"TXU / EFH"} if year <= 2015 else set()
    z.add("Reliant / RRI" if year == 2001 else "American Electric Power")
for z in local.values():
    if "Illinova / Dynegy" in z:
        z.add("Dynegy")


def seller_stats(d, unknown, pre, affiliates):
    d = d[d > 0].sort_values(ascending=False)
    if d.empty:
        return {pre + "n_sellers": 0}
    share, unknown = d / d.sum(), max(unknown, 0)
    largest = d.copy()
    largest.iloc[0] += unknown
    return {pre + "hhi": hhi(d), pre + "n_sellers": len(d), pre + "n_sellers_1pct": int((share >= .01).sum()),
            pre + "top1_pct": 100 * share.iloc[0], pre + "top3_pct": 100 * share.iloc[:3].sum(), pre + "top1_name": d.index[0],
            pre + "hhi_low": float((100 * d / (d.sum() + unknown)).pow(2).sum()), pre + "hhi_high": hhi(largest),
            pre + "affiliate_pct": 100 * share[[x in affiliates for x in share.index]].sum()}


rows = []
for (state, year), d in s.groupby(["state", "year"]):
    if d.sales_mwh.abs().sum() == 0:
        continue
    known, c = d[d.kind != "not identified"], d[d.kind == "competitive"]
    total = known.sales_mwh.sum()
    pct = lambda x, k: 100 * x[x.kind == k].sales_mwh.sum() / x.sales_mwh.sum() if x.sales_mwh.sum() > 0 else np.nan
    r = {"state": state, "year": year, "sales_twh": total / 1e6, "competitive_supply_pct": pct(known, "competitive"), "cca_supply_pct": pct(known, "cca"),
         "res_competitive_supply_pct": pct(known[known.residential], "competitive"), "nonres_competitive_supply_pct": pct(known[~known.residential], "competitive"),
         "all_hhi": hhi(known.groupby("group").sales_mwh.sum())}
    # sales of retailers EIA does not name; Texas retailers report as bundled, so there only "withheld" counts
    u = d[(d.kind == "not identified") & (d.utility_id_eia.eq(88888) if state == "TX" else d.energy_only)]
    hidden = max(u.sales_mwh.sum(), 0)
    r["retail_unidentified_pct"] = 100 * hidden / (c.sales_mwh.sum() + hidden) if c.sales_mwh.sum() > 0 else np.nan
    for part, part_u, pre in ((c, u, "retail_"), (c[c.residential], u[u.residential], "retail_res_"), (c[~c.residential], u[~u.residential], "retail_nonres_")):
        if part.sales_mwh.sum() > 0:
            r.update(seller_stats(part.groupby("group").sales_mwh.sum(), part_u.sales_mwh.sum(), pre, local.get((state, year), set())))
    r["retail_res_hhi_customers"] = hhi(c[c.residential].groupby("group").customers.sum())
    r["retail_hhi_ungrouped"] = hhi(c.groupby("utility_id_eia").sales_mwh.sum()) if c.sales_mwh.sum() > 0 else np.nan
    rows.append(r)
reform = pd.read_csv(BUILD / "state_reform.csv")[["state", "year", "choice_any"]]
R = pd.DataFrame(rows).merge(reform, on=["state", "year"], how="right")
x = R.competitive_supply_pct.fillna(0)
R["retail_market_flag"] = np.select([R.choice_any.eq(0) & x.gt(0), x.eq(0), R.competitive_supply_pct.lt(1), R.retail_unidentified_pct.gt(10)],
                                    ["no choice law", "no retailers", "thin (<1% of sales)", "EIA adjustment >10%"], "ok")
R.loc[R.state.eq("TX") & R.year.eq(2001), "retail_market_flag"] = "pilot only"
R.loc[R.state.eq("ME") & R.year.le(2014), "retail_market_flag"] = "includes default service"    # default supply filed as marketer sales
R["retail_res_flag"] = np.where(R.retail_res_n_sellers.fillna(0).eq(0), "no retailers",
                                np.where(R.res_competitive_supply_pct.lt(1), "thin (<1% of residential sales)", "ok"))

# ================================================================ generation
K = ["year", "plant_id_eia", "generator_id"]
y = pudl("out_eia__yearly_generators", K[1:] + ["report_date", "utility_id_eia", "utility_name_eia", "state", "operational_status", "capacity_mw",
                                                "net_generation_mwh", "prime_mover_code", "energy_source_code_1"])
o = pudl("core_eia860__scd_ownership")
names = pd.concat([y[["year", "utility_id_eia", "utility_name_eia"]].set_axis(["year", "i", "n"], axis=1),
                   o[["year", "owner_utility_id_eia", "owner_utility_name_eia"]].set_axis(["year", "i", "n"], axis=1)]).dropna().drop_duplicates(["year", "i"])
latest_owner = names.sort_values("year").groupby("i").n.last().to_dict()
name_in = {(int(a), int(b)): c for a, b, c in names.itertuples(index=False)}
g = y[(y.operational_status == "existing") & y.capacity_mw.notna() & y.state.notna() & y.year.between(2001, 2025)]
g = g[~(g.prime_mover_code.astype(str).isin(["BA", "PS", "FW", "ES"]) | g.energy_source_code_1.astype(str).eq("MWH"))]
o = o.dropna(subset=["fraction_owned", "owner_utility_id_eia"]).groupby(K + ["owner_utility_id_eia"], as_index=False).fraction_owned.sum()
o = o[o.fraction_owned > 0]
o["f"] = o.fraction_owned / o.groupby(K).fraction_owned.transform("sum")
m = g.merge(o[K + ["owner_utility_id_eia", "f"]], on=K, how="left")
m["owner"] = m.owner_utility_id_eia.fillna(m.utility_id_eia).astype("Int64")
m = m.dropna(subset=["owner"]).astype({"owner": int})
m["f"] = m.f.fillna(1.0)
m["cap"] = m.capacity_mw * m.f
m["firm"] = m.cap.where(~m.energy_source_code_1.astype(str).isin(["WND", "SUN"]), 0.0)
m["gen"] = m.net_generation_mwh.clip(lower=0) * m.f

OWNERS = load_rules("generation_owner_groups.csv")
a = pudl("core_eia860__scd_utilities", ["utility_id_eia", "report_date", "street_address", "zip_code"]).dropna()
a["street"] = a.street_address.astype(str).str.upper().str.replace(r"[^A-Z0-9 ]", "", regex=True)
address = {}
for _, r in coding("generation_owner_addresses.csv").groupby("rule", sort=False):
    hit = a[a.street.str.startswith(r.street_address_starts.iloc[0]) & a.zip_code.astype(str).str.startswith(r.zip_starts.iloc[0])]
    for u, year in hit[["utility_id_eia", "year"]].itertuples(index=False):
        address.setdefault(int(u), []).append((int(year), sorted(zip(r.first_year.astype(int), r.group))))


def owner_group(u, year):
    """Order: EIA ID rule, parent from Form 1, name rule, headquarters address (at most 5 years away), own name."""
    if u == 99999:
        return "(not identified)"
    name = name_in.get((year, u)) or latest_owner.get(u, "?")
    periods = next((p for ids, _, p in reversed(OWNERS) if u in ids), None)
    if periods is None:
        parent = PARENT.get((u, year))
        if parent and parent not in NO_GROUP | {JOINT}:
            return SAME_NAME.get(parent, parent)
        periods = next((p for _, rx, p in OWNERS if rx and rx.search(name)), None)
    group = at(periods, year) if periods else None
    if group and not group.startswith("own"):
        return group
    if u in address:
        found, periods = min(address[u], key=lambda t: abs(t[0] - year))
        if abs(found - year) <= 5 and at(periods, year):
            return at(periods, year)
    return f"{latest_owner.get(u, name)} [{u}]"


k = m[["owner", "year"]].drop_duplicates()
k["group"] = [owner_group(u, year) for u, year in k.itertuples(index=False)]
m = m.merge(k, on=["owner", "year"])
rows = []
for (state, year), d in m.groupby(["state", "year"]):
    r = {"state": state, "year": year}
    for v, unit in (("cap", "gw"), ("firm", "gw"), ("gen", "twh")):
        q = d.groupby("group")[v].sum()
        total = q.sum()
        if total <= 0 or (v == "gen" and year <= 2002):         # EIA generation data are incomplete before 2003
            continue
        share = (100 * q[q.index != "(not identified)"] / total).sort_values(ascending=False)
        r.update({f"{v}_total_{unit}": total / (1e6 if v == "gen" else 1e3), f"{v}_hhi": (share ** 2).sum(),
                  f"{v}_hhi_ungrouped": ((100 * d[d.owner != 99999].groupby("owner")[v].sum() / total) ** 2).sum(),
                  f"{v}_top1_pct": share.iloc[0], f"{v}_top1_name": share.index[0], f"{v}_top3_pct": share.iloc[:3].sum(),
                  f"{v}_effective_owners": 1e4 / (share ** 2).sum()})
    rows.append(r)
G = pd.DataFrame(rows)

M = R.drop(columns=["choice_any"]).merge(G, on=["state", "year"], how="left").sort_values(["state", "year"]).round(3)
assert len(M) == 51 * 25
M.to_csv(BUILD / "market_concentration.csv", index=False)
print("Market concentration:", M.shape, "| usable retail HHI in", int(M.retail_market_flag.eq("ok").sum()), "state-years")
