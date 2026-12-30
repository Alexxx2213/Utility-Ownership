# Parent companies by year

Who controlled each electric utility at the end of each year, 1994-2025, from FERC Form 1 page 102.

| File | Use it for |
|---|---|
| `eia_utility_year_parents.csv` | Merging with EIA data, by `utility_id_eia` and `year`. Already merged into the panel |
| `utility_year_parents_ferc1.csv` | Checking a case: same information by FERC respondent, with the page 102 text and sources |

## Key columns
In the EIA file most names start with `parent_`.
- `ultimate_parent`, `control_country`, `foreign_control`: the controlling party, its country, and Y or N.
- `ownership_pct`: percent held by that party. For consortia, usually the largest holder only.
- `foreign_minority_holder`, `foreign_minority_country`, `foreign_minority_pct`: foreign owners without control.
- `guess = Y`: inferred, no source document found (19 rows).

## Judgement calls
- **ALLETE (2025):** US control (GIP/BlackRock 60%), with a 40% Canadian minority.
- **Duquesne Light:** no majority holder since 2011. Coded Australia through 2014 and Singapore from 2015.
- **Puget Sound Energy:** coded Australia through 2018 and Canada from 2019.

Gas distributors do not file Form 1, so they are not covered.
