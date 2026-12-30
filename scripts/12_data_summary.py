"""Step 12. Descriptive statistics of the deal list and the two panels.

Deals: the main sample (scope = core). Electric: rows with customers, without retail power marketers.
Gas: rows with residential, commercial or industrial customers, without customers reported twice.
Each row counts once; nothing is weighted by customers.

In:  national_deal_list/national_deal_list.csv, build/eia861_panel.parquet, build/gas_panel.parquet
Out: build/data_summary.csv (all numbers), build/data_summary.md (the tables)
"""
import pandas as pd
from common import BUILD, ROOT

deals = pd.read_csv(ROOT / "national_deal_list" / "national_deal_list.csv", dtype=str, keep_default_na=False)
core = deals[deals.scope.eq("core")]
e = pd.read_parquet(BUILD / "eia861_panel.parquet")
e = e[e.customers_distribution_clean.gt(0) & ~e.entity_type.eq("Retail Power Marketer").fillna(False).astype(bool)].copy()
e["price"] = e.res_avg_price_bundled_cents_kwh.astype(float).where(lambda s: s.gt(0))
g = pd.read_parquet(BUILD / "gas_panel.parquet")
g["n"] = g[["customers_residential", "customers_commercial", "customers_industrial"]].sum(axis=1)
g = g[g.n.gt(0) & g.duplicate_customers.ne("Y")].copy()
g["price"] = g.price_residential.where(g.price_residential_flag.eq("ok"))

rows, md = [], ["# Descriptive statistics", "", "Made by `scripts/12_data_summary.py`. All numbers are also in `data_summary.csv`.", ""]


def table(title, note, head, body):
    md.extend([f"## {title}", ""] + ([note, ""] if note else []) + ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)])
    md.extend("| " + " | ".join(r) + " |" for r in body)
    md.append("")


def add(part, group, **numbers):
    rows.extend({"table": part, "row": group, "statistic": k, "value": round(float(v), 4)} for k, v in numbers.items())


# ---------------------------------------------------------------- deals
foreign = core.direction.str.contains("F->|->F", regex=True)
kind = core.sector.replace({"gas+electric": "electric+gas"})
body = []
for k, name in {"electric": "Electric", "electric+gas": "Electric and gas", "gas": "Gas", "transmission": "Transmission"}.items():
    a, b = int((kind.eq(k) & foreign).sum()), int((kind.eq(k) & ~foreign).sum())
    add("deals", name, foreign_involved=a, us_only=b)
    body.append([name, str(a), str(b), str(a + b)])
add("deals", "Total", foreign_involved=foreign.sum(), us_only=(~foreign).sum())
body.append(["**Total**", str(int(foreign.sum())), str(int((~foreign).sum())), str(len(core))])
table("Deals in the main sample", "Control of a whole company changed, 2001 or later.", ["Sector", "A foreign owner on at least one side", "US owners only", "Total"], body)


# ---------------------------------------------------------------- panels
def spread(part, items):
    body = []
    for name, s, digits in items:
        s = s.dropna().astype(float)
        r = dict(rows=len(s), mean=s.mean(), sd=s.std(), p10=s.quantile(.1), median=s.median(), p90=s.quantile(.9))
        add(part, name, **r, min=s.min(), max=s.max())
        body.append([name, f"{len(s):,}"] + [f"{r[k]:,.{digits}f}" for k in ("mean", "sd", "p10", "median", "p90")])
    return body


HEAD = ["Variable", "Observations (utility-state-years)", "Mean", "Std. dev.", "10th pct.", "Median", "90th pct."]
table(f"Electric panel, {e.year.min()}-{e.year.max()}", "One row is one utility in one state in one year. Outage data start in 2013.", HEAD, spread("electric panel", [
    ("Customers per utility", e.customers_distribution_clean, 0),
    ("Residential price, cents per kWh", e.price, 2),
    ("Outage minutes per customer, without major events", e.saidi_wo_med, 1),
    ("Outage minutes per customer, with major events", e.saidi_w_med, 1),
    ("Outages per customer, without major events", e.saifi_wo_med, 2)]))
table(f"Gas panel, {g.year.min()}-{g.year.max()}", "One row is one company in one state in one year.", HEAD, spread("gas panel", [
    ("Customers per utility", g.n, 0), ("Residential price, dollars per thousand cubic feet", g.price, 2)]))

# ---------------------------------------------------------------- owners in the last year
PUBLIC = ["Cooperative", "Municipal", "Political Subdivision", "State", "Federal"]
y = e[e.year.eq(e.year.max())]
is_foreign = y.parent_foreign_control.eq("Y").fillna(False).astype(bool)
investor = y.entity_type.eq("Investor Owned").fillna(False).astype(bool)
public = y.entity_type.astype(object).isin(PUBLIC)
body = []
for name, d in {"Foreign-controlled": y[is_foreign], "US investor-owned": y[investor & ~is_foreign], "Public and cooperative": y[public & ~is_foreign]}.items():
    c = d.customers_distribution_clean.sum() / 1e6
    add("electric owners", name, rows=len(d), customers_million=c, median_residential_price=d.price.median(), median_outage_minutes=d.saidi_wo_med.median())
    body.append([name, f"{len(d):,}", f"{c:.1f}", f"{d.price.median():.1f}", f"{d.saidi_wo_med.median():.0f}"])
table(f"Electric utilities by owner, {y.year.max()}", "", ["Owner", "Rows", "Customers, million", "Median residential price, cents per kWh", "Median outage minutes, without major events"], body)

y = g[g.year.eq(g.year.max())]
body = []
for name, code in {"Foreign-controlled": "Y", "US-controlled": "N", "Public, or owner not known": ""}.items():
    d = y[y.foreign_controlled.eq(code)]
    add("gas owners", name, rows=len(d), customers_million=d.n.sum() / 1e6, median_residential_price=d.price.median())
    body.append([name, f"{len(d):,}", f"{d.n.sum() / 1e6:.1f}", f"{d.price.median():.1f}"])
table(f"Gas utilities by owner, {y.year.max()}", "", ["Owner", "Rows", "Customers, million", "Median residential price, dollars per thousand cubic feet"], body)

md += ["## How to read this", "",
       "- Most utilities are small, so the mean is far above the median.",
       "- Prices are in current dollars and cover customers who buy from the utility.",
       "- A few reported outage values are extreme, so the median is the safer number.",
       "- The owner tables describe the groups. They do not show an effect of foreign ownership. Many foreign-controlled electric utilities are in New England and New York, where US-controlled utilities also charge more than elsewhere."]
pd.DataFrame(rows).to_csv(BUILD / "data_summary.csv", index=False, lineterminator="\n")
(BUILD / "data_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
print("deals", len(core), "| electric rows", len(e), "| gas rows", len(g))
