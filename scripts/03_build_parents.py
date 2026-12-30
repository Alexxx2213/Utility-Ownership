"""Step 3. Who controlled each electric utility at the end of each year, 1994-2025.

Starts from the text of FERC Form 1, page 102 (Control Over Respondent).
  a. Match the text to a parent with the rules in parent_rules.csv; the first matching rule wins.
  b. Apply the hand-checked cases in parent_overrides.csv and fill gaps between years with the same parent.
  c. Rows with no text are marked as inferred, unless SEC 10-K filings show that the company had no parent.
  d. Apply the second review (parent_review.csv) and the corrections (parent_corrections.csv).
  e. Move from FERC respondent IDs to EIA utility IDs.

In:  data/raw/ferc1/*.csv, data/coding/parent_*.csv, ferc1_eia_links_by_hand.csv, parents_without_form1.csv, texas_parent_links.csv
Out: build/parents_by_ferc_id.csv, build/parents_by_eia_id.csv
"""
import re
import warnings
import numpy as np
import pandas as pd
from common import BUILD, RAW, coding

warnings.filterwarnings("ignore", message="This pattern")
ID = ["utility_id_ferc1", "year"]
read = lambda f: pd.read_csv(RAW / "ferc1" / f, dtype=str, keep_default_na=False).astype({"utility_id_ferc1": int})

RULES = [(re.compile(r.pattern, re.I), r.ultimate_parent, r.control_country, r.parent_type, int(r.first_year), int(r.last_year))
         for r in coding("parent_rules.csv").itertuples()]
NO_PARENT = re.compile(r"^(none|not applicable|n/?a|no\b|nothing|not under|the company was not under|respondent is not controlled|no corporation"
                       r"|no person|no entity|there (is|was|were) no|not controlled)", re.I)
NO_PARENT_ANYWHERE = re.compile(r"not (under|subject to) (the )?control|no (other )?(corporation|company|entity|person)s? (held|has|had|have|exercise)", re.I)
WHOLLY = re.compile(r"wholly[- ]owned|100\s?%|100 percent|all (of )?(the )?(issued and )?(outstanding )?(shares of )?(its |the )?(common|capital) stock"
                    r"|all outstanding shares|all of the (issued and )?outstanding|owns all|sole (member|stockholder|shareholder)|entire issue", re.I)


# ---------------------------------------------------------------- a. text -> parent
def match(text, year):
    for rx, parent, country, kind, y0, y1 in RULES:
        if y0 <= year <= y1 and rx.search(text):
            return parent, country, kind, "rule"
    if len(text.strip()) >= 3 and (NO_PARENT.search(text.strip()) or NO_PARENT_ANYWHERE.search(text)):
        return "SELF", None, "self", "self_none_text"
    return None, None, None, ""


t = read("page102_text_1994_2025.csv").astype({"year": int})
FIELDS = ["ultimate_parent", "control_country", "parent_type", "assignment"]
t = pd.concat([t, pd.DataFrame([match(x, y) for x, y in zip(t.text, t.year)], columns=FIELDS, dtype=object)], axis=1)
filers = read("form1_filers_by_year.csv").astype({"year": int})
d = filers.merge(t.drop(columns="utility_name_ferc1"), on=ID, how="left").sort_values(ID).reset_index(drop=True)
for c in FIELDS[:3]:
    d[c] = d[c].astype(object).where(d[c].notna(), None)
d["text"], d["assignment"] = d.text.fillna(""), d.assignment.fillna("")
name = d.utility_name_ferc1
has = lambda rx: name.str.contains(rx, case=False, regex=True)

# owners that follow from the kind of company
d.loc[has(r"cooperative|coop\b|electric association|power association|generation (?:&|and) transmission|g&t|connexus|united power, inc|inland power"
          r"|wells rural|midwest energy inc"), FIELDS] = ["Member-owned cooperative", "US", "cooperative", "name_class"]
d.loc[has(r"light department|village of|city of|municipal|public power district|board of public"), FIELDS] = [
    "Municipal/public utility", "US", "public", "name_class"]
d.loc[has(r"independent system operator|pjm settlement|pjm interconnection|midcontinent independent|southwest power pool|iso new england"), FIELDS] = [
    "ISO/RTO (non-profit)", "US", "nonprofit", "name_class"]
JOINT = "Utility JV (several utility owners)"
joint = has(r"new york transco|yankee|vermont electric (?:power|transmission)|vermont transco|wisconsin river power|midwest electric power|maine electric power")
d.loc[joint & d.ultimate_parent.isna(), FIELDS] = [JOINT, "US", "utility_jv", "name_class"]
d.loc[joint, "parent_type"] = "utility_jv"

# ---------------------------------------------------------------- b. hand-checked cases, gaps
d["ownership_pct"] = np.nan


def overrides(d):
    for r in coding("parent_overrides.csv").itertuples():
        m = has(r.pattern) & d.year.between(int(r.first_year), int(r.last_year))
        for c in FIELDS[:3]:
            if getattr(r, c):
                d.loc[m, c] = getattr(r, c)
                d.loc[m, "assignment"] = "manual"
        if r.ownership_pct:
            d.loc[m, "ownership_pct"] = np.nan if r.ownership_pct == "not known" else float(r.ownership_pct)


overrides(d)
for _, g in d.groupby("utility_id_ferc1"):
    idx = g.index.tolist()
    for i in idx:
        if d.at[i, "assignment"]:
            continue
        p = max((j for j in idx if j < i and d.at[j, "assignment"]), default=None)      # rows filled above count as known
        n = min((j for j in idx if j > i and d.at[j, "assignment"]), default=None)
        if p is None:
            continue
        if n is not None and d.at[p, "ultimate_parent"] == d.at[n, "ultimate_parent"]:
            how = "filled_between_same_parent"
        elif (n is None and d.at[i, "year"] - d.at[p, "year"] <= 5) or (n is not None and d.at[p, "ultimate_parent"] == "SELF"):
            how = "carried_forward"
        else:
            continue
        for c in FIELDS[:3]:
            d.at[i, c] = d.at[p, c]
        d.at[i, "assignment"] = how
d.loc[d.assignment.eq("") & (d.text.str.len() < 5), FIELDS] = ["SELF", "US", "self", "self_no_page102_entry"]
d.loc[d.assignment.eq(""), "assignment"] = "unknown"


def name_self(d):
    s = d.ultimate_parent.eq("SELF")
    d.loc[s, "ultimate_parent"] = name[s] + " (self/independent)"
    return s


s = name_self(d)
d.loc[s, "control_country"], d.loc[s, "parent_type"] = "US", "self"


def percent(text):
    if WHOLLY.search(text):
        return 100.0
    return max((float(x) for x in re.findall(r"(\d{2,3}(?:\.\d+)?)\s?%", text) if 50 <= float(x) <= 100), default=np.nan)


m = d.ownership_pct.isna() & d.parent_type.ne("self")
d.loc[m, "ownership_pct"] = d.text[m].map(percent)
d.loc[d.parent_type.eq("self"), "ownership_pct"] = np.nan
overrides(d)
for r in coding("parent_ownership_pct.csv").itertuples():
    d.loc[has(r.pattern) & d.ultimate_parent.eq(r.ultimate_parent) & d.year.between(int(r.first_year), int(r.last_year)),
          "ownership_pct"] = float(r.ownership_pct)
name_self(d)

d["foreign_minority_holder"], d["foreign_minority_country"], d["foreign_minority_pct"] = "", "", 0.0
for r in coding("parent_foreign_minority.csv").itertuples():
    m = has(r.pattern) & d.year.between(int(r.first_year), int(r.last_year))
    for c, v in (("foreign_minority_holder", r.holder), ("foreign_minority_country", r.country)):
        d.loc[m, c] = (d.loc[m, c] + "; " + v).str.strip("; ")
    d.loc[m, "foreign_minority_pct"] += float(r.pct or 0)
d["foreign_minority_pct"] = d.foreign_minority_pct.replace(0, np.nan)

mixed = d.parent_type.eq("utility_jv") & ~has("Maine Electric Power|Safe Harbor|Ohio Valley|Indiana-Kentucky|Electric Energy, Inc")
d.loc[mixed, ["ultimate_parent", "control_country"]] = [JOINT, "mixed"]
d["foreign_control"] = np.where(d.control_country.isna() | d.control_country.isin(["unknown", "mixed"]), "", np.where(d.control_country.eq("US"), "N", "Y"))
fund = coding("parent_fund_details.csv").set_index("ultimate_parent")
company = d.parent_type.isin(["strategic_listed", "strategic_private", "industrial", "other_public_owner"])
for c, other in (("manager_registered_country", d.control_country), ("known_foreign_lp", "n/a (strategic or listed owner)")):
    d[c] = d.ultimate_parent.map(fund[c]).astype(object)
    d.loc[d[c].isna() & company, c] = other

# ---------------------------------------------------------------- c. inferred rows against SEC 10-K filers
d["guess"] = np.where(d.assignment.isin(["carried_forward", "self_no_page102_entry"]) | d.ultimate_parent.fillna("").str.contains("unverified"), "Y", "")
ev = {(a, int(b)): c for a, b, c in read("sec_10k_filers.csv")[["utility_id_ferc1", "year", "co_registrants"]].itertuples(index=False)}


def parent_of(filer, year):
    return next((p for rx, p, _, _, y0, y1 in RULES if y0 <= year <= y1 and rx.search(filer)), None)


for i in d.index[d.guess.eq("Y")]:
    u, y = d.at[i, "utility_id_ferc1"], d.at[i, "year"]
    if (u, y) in ev:
        with_parent = {parent_of(x, y) for x in ev[u, y].split("; ")} - {None}
        if (ev[u, y] == "") if d.at[i, "parent_type"] == "self" else (d.at[i, "ultimate_parent"] in with_parent):
            d.at[i, "guess"] = ""
alone = lambda u, y: ev.get((u, y)) == ""
for i in d.index[d.guess.eq("Y") & d.parent_type.eq("self")]:       # filed alone both before and after
    u, y = d.at[i, "utility_id_ferc1"], d.at[i, "year"]
    if (alone(u, y - 2) or alone(u, y - 1)) and (alone(u, y + 1) or alone(u, y + 2)):
        d.at[i, "guess"] = ""

# ---------------------------------------------------------------- d. second review and corrections
COLS = ["ultimate_parent", "control_country", "foreign_control", "parent_type", "ownership_pct", "manager_registered_country", "known_foreign_lp",
        "foreign_minority_holder", "foreign_minority_country", "foreign_minority_pct", "assignment", "guess"]
NUM = ["ownership_pct", "foreign_minority_pct"]
first = d[["utility_id_ferc1", "utility_name_ferc1", "year"] + COLS].copy()     # before the review: used to choose between respondents in (e)
f = first.astype({c: object for c in COLS})
for _, g in coding("parent_review.csv").groupby("step", sort=False):
    r = g.iloc[0]
    m = f.utility_id_ferc1.eq(int(r.utility_id_ferc1)) & f.year.between(int(r.first_year), int(r.last_year))
    if r.only_inferred_rows:
        m &= f.guess.eq("Y")
    assert m.any(), r.utility_id_ferc1
    for c, v in zip(g.column, g.value):
        if c:
            f.loc[m, c] = (float(v) if v else np.nan) if c in NUM else v
    if r.outcome != "still inferred":
        f.loc[m, ["guess", "assignment"]] = ["", "reviewed"]
f["correction_note"] = ""


def same(cell, text, number):
    if pd.isna(cell) or cell == "" or text == "":
        return (pd.isna(cell) or cell == "") and text == ""
    return abs(float(cell) - float(text)) < 1e-6 if number else str(cell) == text


for r in coding("parent_corrections.csv").itertuples():
    number = r.column in NUM
    if not r.column:        # a note only, no value changed
        f.loc[f.utility_id_ferc1.eq(int(r.utility_id_ferc1)) & f.year.eq(int(r.year)), "correction_note"] = r.reason
        continue
    for i in f.index[f.utility_id_ferc1.eq(int(r.utility_id_ferc1)) & f.year.eq(int(r.year))]:
        if same(f.at[i, r.column], r.old_value, number):       # a cell changes only if it still holds the old value
            f.at[i, r.column] = (float(r.new_value) if r.new_value else np.nan) if number else r.new_value
            f.at[i, "correction_note"] = r.reason
        else:
            assert same(f.at[i, r.column], r.new_value, number), ("unexpected value", f.at[i, r.column], r)
f.to_csv(BUILD / "parents_by_ferc_id.csv", index=False)

# ---------------------------------------------------------------- e. EIA utility IDs
links = pd.concat([read("ferc1_eia_ids.csv"), coding("ferc1_eia_links_by_hand.csv")])[["utility_id_ferc1", "utility_id_eia"]].astype(float).astype(int)
x = first.merge(links, on="utility_id_ferc1")
# if two respondents share an EIA ID, keep the better documented one; a generation company only if there is no other
rank = {"manual": 0, "rule": 1, "filled_between_same_parent": 2, "self_none_text": 3, "carried_forward": 4, "name_class": 5,
        "self_no_page102_entry": 6, "unknown": 9}
x["rank"] = x.assignment.map(rank) + np.where(x.utility_name_ferc1.str.contains("Generat", case=False), 10, 0)
x = x.sort_values(["utility_id_eia", "year", "rank"], kind="stable").drop_duplicates(["utility_id_eia", "year"])
pairs = list(x[["utility_id_eia", "year", "utility_id_ferc1"]].itertuples(index=False, name=None))
taken = {(e, y) for e, y, _ in pairs}
form1 = set(zip(f.utility_id_ferc1, f.year))
for r in coding("texas_parent_links.csv").itertuples():
    e, u = int(r.utility_id_eia), int(r.utility_id_ferc1)
    pairs += [(e, y, u) for y in range(int(r.first_year), int(r.last_year) + 1) if (e, y) not in taken and (u, y) in form1]
taken = {(e, y) for e, y, _ in pairs}
e = pd.DataFrame(pairs, columns=["utility_id_eia", "year", "utility_id_ferc1"]).merge(f, on=ID, how="left")
hand = []
for r in coding("parents_without_form1.csv").itertuples():
    for y in range(int(r.first_year), int(r.last_year) + 1):
        if (int(r.utility_id_eia), y) in taken:
            continue
        row = dict(utility_id_eia=int(r.utility_id_eia), year=y, ultimate_parent=r.ultimate_parent, control_country=r.control_country,
                   foreign_control="N" if r.control_country == "US" else "Y", parent_type=r.parent_type, assignment="manual_eia_level (no Form 1 row)")
        if not r.note:
            row.update(manager_registered_country=r.control_country, known_foreign_lp="n/a (strategic or listed owner)")
        hand.append(row)
e = pd.concat([e, pd.DataFrame(hand)], ignore_index=True).sort_values(["utility_id_eia", "year"])
assert not e.duplicated(["utility_id_eia", "year"]).any()
e["utility_id_ferc1"] = e.utility_id_ferc1.astype("Int64")
e = e[["utility_id_eia", "year"] + [c for c in f if c != "year"]].rename(columns={c: "parent_" + c for c in COLS})
e.to_csv(BUILD / "parents_by_eia_id.csv", index=False)
print("Parent table:", len(f), "rows by FERC respondent,", len(e), "rows by EIA utility,", int(f.guess.eq("Y").sum()), "rows still inferred")
