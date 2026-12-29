# Parent companies by utility and year

Who controlled each electric utility at the end of each year, 1994-2025, read from FERC Form 1 page 102 (Control Over Respondent).

| File | What it is |
|---|---|
| `utility_year_parents_ferc1.csv` | Main table: 6,828 rows, 385 Form 1 respondents. Includes the page 102 text |
| `eia_utility_year_parents.csv` | The same information by EIA utility ID and year: 6,393 rows |
| `corrections_parents.csv` | 140 cell corrections with old value, new value and reason |

## Main columns
In the EIA version the names start with `parent_`.
- `ultimate_parent`: controlling party at year end. A deal that closes during a year counts from that year.
- `control_country`: headquarters country of the controlling party. `foreign_control`: Y or N; blank for joint ventures coded `mixed`.
- `ownership_pct`: percent held by the controlling party. For most consortia this is the largest holder only.
- `foreign_minority_holder`, `foreign_minority_country`, `foreign_minority_pct`: foreign owners that do not control the utility.
- `manager_registered_country`, `known_foreign_lp`: for robustness checks.
- `guess`: Y = inferred, no source document found (19 rows).
- `correction_note`: basis for a corrected value. The `rule` and `evidence` columns were not updated for corrected rows.

## Known gaps
- Electric companies only. Gas distributors do not file Form 1.
- Companies without retail customers (generators, transmission companies, joint ventures) were classified less carefully.
- `corrections_parents.csv` differs from the main tables for Duquesne: its 2016 country ("undecided") and its 2015 and 2016 minority percentages are **not** used. The main tables hold the current values.
- Puget 2019-2025 shows `ownership_pct` 100 for the Canadian group and also a foreign minority holder, so the two columns overlap.

## Open coding questions
- **ALLETE (2025):** GIP/BlackRock 60%, CPP Investments (Canada) 40%. Coded US control with a 40% foreign minority; the deal lists call it `D->F (partial)`.
- **AES (closed 2026-12-02, after this table ends):** GIP 36.625%, EQT 33.375%, CalPERS 20%, QIA 10%. The deal lists call it `D->F (partial)`, with US control and a 43.375% foreign stake.
- **Duquesne Light:** no majority holder since 2011. Coded Australia (Macquarie group) through 2014 and Singapore (GIC, the largest holder) from 2015. It is foreign-controlled under every option. The 2016 minority share is 58.85% here, or 68.99% if John Hancock (owned by Manulife, Canada) is counted as foreign.
- **Puget Sound Energy (2019):** coded Australia through 2018 and Canada from 2019.

## Source
FERC Form 1: original database files for 1994-2020 and PUDL's XBRL data for 2021-2025.
