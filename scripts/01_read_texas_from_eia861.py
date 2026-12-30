"""Step 1. Texas wires companies, read from the original EIA-861 zip files.

The cleaned EIA-861 tables (PUDL) leave these companies out.
In:  data/raw/eia861/f8612013.zip ... f8612025.zip
Out: build/texas_delivery.csv     customers, MWh and revenue, 2020-2025 (Delivery_Companies sheets)
     build/texas_reliability.csv  outage indices and customer counts, 2013-2025 (Reliability sheets)
"""
import io
import re
import zipfile
import pandas as pd
from common import BUILD, RAW

WIRES = [44372, 8901, 3278, 20404, 40051]   # Oncor, CenterPoint, AEP Texas Central, AEP Texas North, Texas-New Mexico Power


def number(s):
    s = s.astype(str).str.replace(",", "").str.strip().replace({".": None, "": None, "nan": None})
    return pd.to_numeric(s, errors="coerce")


def header_row(d):
    return next(i for i in range(6) if any("utility number" in str(v).lower() for v in d.iloc[i]))


def delivery(z, name, year):
    out = []
    for d in pd.read_excel(io.BytesIO(z.read(name)), sheet_name=None, header=None).values():
        h = header_row(d)
        head = [re.sub(r"\s+", " ", str(v)).strip().lower() for v in d.iloc[h]]
        x = d.iloc[h + 1:]
        x = x[pd.to_numeric(x.iloc[:, 0], errors="coerce").between(2000, 2026)]
        col = lambda pattern: next(i for i, v in enumerate(head) if re.match(pattern, v))
        first = next(i for i, v in enumerate(head) if v.startswith("thousand"))   # residential block; totals are 12 columns on
        r = pd.DataFrame({"year": year, "utility_id_eia": number(x.iloc[:, col("utility number")]),
                          "name": x.iloc[:, col("utility name")].astype(str), "state": x.iloc[:, col("state")].astype(str).str.strip()})
        for prefix, start in (("res_", first), ("", first + 12)):
            r[prefix + "rev"] = number(x.iloc[:, start]) * 1000
            r[prefix + "mwh"] = number(x.iloc[:, start + 1])
            r[prefix + "cust"] = number(x.iloc[:, start + 2])
        out.append(r)
    return pd.concat(out)


def reliability(z, name, year):
    book = pd.ExcelFile(io.BytesIO(z.read(name)))
    t = pd.read_excel(book, sheet_name=next(s for s in book.sheet_names if "state" in s.lower()), header=None)
    h = header_row(t)
    top = t.iloc[:h].ffill(axis=1).fillna("").astype(str).agg(" ".join) if h else pd.Series([""] * t.shape[1])
    cols = [re.sub(r"\s+", " ", f"{a} | {b}") for a, b in zip(top, t.iloc[h].fillna("").astype(str))]
    uid = next(i for i, c in enumerate(cols) if "utility number" in c.lower())
    b = t.iloc[h + 1:]
    b = b[pd.to_numeric(b[uid], errors="coerce").isin(WIRES)]
    return [(year, int(r[uid]), i, c, r[i]) for r in b.itertuples(index=False) for i, c in enumerate(cols)]


deliveries, outages = [], []
for year in range(2013, 2026):
    with zipfile.ZipFile(RAW / "eia861" / f"f861{year}.zip") as z:
        for name in z.namelist():
            f = name.split("/")[-1].lower()
            if f.startswith("delivery_comp"):
                deliveries.append(delivery(z, name, year))
        outages += reliability(z, next(n for n in z.namelist() if re.search("reliab", n, re.I)), year)

d = pd.concat(deliveries)
d = d[d.utility_id_eia.notna()].astype({"utility_id_eia": int})
d.to_csv(BUILD / "texas_delivery.csv", index=False)
pd.DataFrame(outages, columns=["year", "utility_id_eia", "col", "header", "value"]).to_csv(BUILD / "texas_reliability.csv", index=False)
print("Texas wires companies:", len(d), "company-years with deliveries,", d.year.min(), "to", d.year.max())
