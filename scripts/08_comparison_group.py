"""Build the comparison group tables.

Reads   utility_panel/eia861_panel.parquet, utility_panel/deal_eia_crosswalk.csv,
        national_deal_list/national_deal_list.csv, data/rate_freeze_status.csv
Writes  comparison_group/deals_and_data.csv, comparison_group/never_sold_utilities.csv
Run from any folder:  python scripts/08_comparison_group.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "comparison_group"
YEARS_NEEDED = 3        # years of data needed on each side of a deal
MIN_CUSTOMERS = 10_000  # smallest utility used for comparison

# Years in which a parent bought another utility. Its other utilities are left out around then.
BUYERS = {
    "FirstEnergy": [2001, 2011], "Ameren": [2003, 2004], "Exelon": [2012, 2016],
    "Duke Energy": [2006, 2012], "Eversource (Northeast Utilities)": [2004, 2012],
    "WEC Energy Group": [2015], "NextEra Energy": [2019], "Dominion Energy": [2019],
    "CenterPoint Energy": [2019], "Sempra": [2018], "PNM Resources (TXNM)": [2005],
}
NO_CUSTOMERS = {"111": "gas utilities only", "N60": "sale of transmission lines only"}
MINORITY = {"FirstEnergy": "2022 on, transmission only",
            "American Electric Power": "2025, some transmission companies"}


def direction(code):
    for start, name in [("D->F", "US to foreign"), ("F->D", "Foreign to US"), ("F->F", "Foreign to foreign")]:
        if code.startswith(start):
            return name
    return "US to US"


panel = pd.read_parquet(ROOT / "utility_panel" / "eia861_panel.parquet")
deals = pd.read_csv(ROOT / "national_deal_list" / "national_deal_list.csv", dtype={"deal_id": str})
cross = pd.read_csv(ROOT / "utility_panel" / "deal_eia_crosswalk.csv", dtype=str)
freeze = pd.read_csv(ROOT / "data" / "rate_freeze_status.csv", dtype=str).set_index("deal_id").freeze_status

deals = deals[(deals.scope == "core") & (deals.sector != "gas")].sort_values(["year", "deal_id"])
panel = panel[(panel.entity_type.astype(str) != "Retail Power Marketer") & (panel.customers_distribution_clean.fillna(0) > 0)]
panel = panel.assign(
    has_price=panel.res_avg_price_bundled_cents_kwh.notna(),
    has_rel=panel.saidi_wo_med.notna() | panel.saidi_w_med.notna(),
    foreign=panel.parent_foreign_control.astype(str) == "Y",
    choice_customers=panel.utility_choice_full.astype(float) * panel.customers_distribution_clean)

# 1. Utilities in each deal: {deal_id: [(EIA utility ID, state or None)]}
links = {}
for r in cross[(cross.id_system == "eia861") & cross.deal_id.isin(deals.deal_id)].itertuples():
    state = re.search(r"state=='([A-Z]{2})'", str(r.note))
    links.setdefault(r.deal_id, []).append((int(r.utility_id), state.group(1) if state else None))
transmission = set(deals[deals.sector == "transmission"].deal_id)
links = {k: v for k, v in links.items() if k not in transmission}
year_of = deals.set_index("deal_id").year.astype(int)
events = {}
for k, v in links.items():
    for u, state in v:
        events.setdefault(u, []).append((year_of[k], k, state))

# 2. One row per investor-owned utility and year
iou = panel[panel.entity_type.astype(str) == "Investor Owned"].sort_values(["utility_id_eia", "year"])
uy = iou.groupby(["utility_id_eia", "year"]).agg(
    has_price=("has_price", "max"), has_rel=("has_rel", "max"), foreign=("foreign", "max"),
    choice=("choice_customers", "sum"), customers=("customers_distribution_clean", "sum"),
    parent=("parent_ultimate_parent", "first")).reset_index()
uy["choice"] = uy.choice / uy.customers >= 0.5

# 3. Utilities never sold and never foreign-owned
g = uy[~uy.utility_id_eia.isin(list(events))].groupby("utility_id_eia").agg(
    first_year=("year", "min"), last_year=("year", "max"), customers_2025=("customers", "last"),
    foreign=("foreign", "sum"), price_years=("has_price", "sum"), reliability_years=("has_rel", "sum"),
    retail_choice_years=("choice", "sum"), parent=("parent", "last"))
g = g[(g.last_year == 2025) & (g.foreign == 0) & (g.customers_2025 >= MIN_CUSTOMERS)]
names = iou.groupby("utility_id_eia").agg(utility=("utility_name_eia", "last"),
                                          states=("state", lambda x: ", ".join(sorted(set(map(str, x))))))
g = g.join(names).reset_index()
g["parent_bought_another_utility"] = g.parent.map(lambda p: "; ".join(map(str, BUYERS.get(p, []))))
g["foreign_minority_stake"] = g.parent.map(lambda p: MINORITY.get(p, ""))
g["parent"] = g.parent.fillna(g.utility)
g["customers_2025"] = g.customers_2025.astype(int)
g = g.sort_values("customers_2025", ascending=False)[
    ["utility_id_eia", "utility", "states", "parent", "first_year", "last_year", "customers_2025", "price_years",
     "reliability_years", "retail_choice_years", "parent_bought_another_utility", "foreign_minority_stake"]]
never_sold = set(g[g.price_years >= 20].utility_id_eia)

# 4. Years of data around each deal, and how many utilities it can be compared with
by_utility = {u: z.set_index("year") for u, z in uy.groupby("utility_id_eia")}
rows = []
for r in deals.itertuples():
    y = int(r.year)
    row = dict(deal_id=r.deal_id, year=y, utility=r.utility.replace(" -> ", " to "), states=r.states, direction=direction(r.direction))
    if r.deal_id not in links:
        rows.append({**row, "note": NO_CUSTOMERS.get(r.deal_id, "transmission only")})
        continue
    mask = pd.Series(False, index=panel.index)
    for u, state in links[r.deal_id]:
        mask |= (panel.utility_id_eia == u) & ((panel.state == state) if state else True)
    h = panel[mask]
    price, rel = h[h.has_price].year.unique(), h[h.has_rel].year.unique()
    pb, pa, rb, ra = (price < y).sum(), (price > y).sum(), (rel < y).sum(), (rel > y).sum()
    w = h[h.year.between(y - 3, y + 3)].dropna(subset=["utility_choice_full"])
    choice = w.choice_customers.sum() / w.customers_distribution_clean.sum() if len(w) else np.nan
    other = sorted({(yy, k) for u, s in links[r.deal_id] for yy, k, s2 in events[u]
                    if k != r.deal_id and abs(yy - y) <= 3 and (s is None or s2 is None or s == s2)})
    row.update({
        "eia_utility_ids": "; ".join(str(u) + (f" ({s} only)" if s else "") for u, s in links[r.deal_id]),
        "price_years_before": pb, "price_years_after": pa, "reliability_years_before": rb, "reliability_years_after": ra,
        "price_usable": "Y" if min(pb, pa) >= YEARS_NEEDED else "N",
        "reliability_usable": "Y" if min(rb, ra) >= YEARS_NEEDED else "N",
        "retail_choice": "" if np.isnan(choice) else "Y" if choice >= 0.5 else "N",
        "other_control_change_within_3_years": "; ".join(f"deal {k} ({yy})" for yy, k in other),
        "rate_freeze": freeze.get(r.deal_id, "Not checked")})
    if row["price_usable"] == "Y":
        window, never, not_in_window = range(y - 3, y + 4), 0, 0
        for u, z in by_utility.items():
            if not set(window) <= set(z.index):
                continue
            z = z.loc[list(window)]
            if (z.has_price.all() and not z.foreign.any() and z.customers.iloc[-1] >= MIN_CUSTOMERS
                    and not any(abs(yy - y) <= 3 for yy, _, _ in events.get(u, []))
                    and not any(abs(b - y) <= 3 for b in BUYERS.get(z.parent.iloc[3], []))
                    and (z.choice.mean() >= 0.5) == (choice >= 0.5)):
                not_in_window += 1
                never += u in never_sold
        row.update(comparison_never_sold=never, comparison_not_sold_in_window=not_in_window)
    rows.append(row)
out = pd.DataFrame(rows)
for c in out.columns[out.columns.str.startswith(("price_years", "reliability_years", "comparison_"))]:
    out[c] = out[c].astype("Int64")

OUT.mkdir(exist_ok=True)
out.to_csv(OUT / "deals_and_data.csv", index=False, lineterminator="\n")
g.to_csv(OUT / "never_sold_utilities.csv", index=False, lineterminator="\n")
print(out.assign(foreign=out.direction != "US to US").groupby("foreign")[["price_usable", "reliability_usable"]].agg(lambda x: (x == "Y").sum()))
print("never sold:", len(g))
