# Utility Ownership

Research on US electric and gas utilities that changed hands between domestic and foreign owners, and how those changes affect rates, investment, reliability and regulation.

## Contents

| Folder | What it is |
|---|---|
| `original_49_deals/` | The 49 deals from the starter brief, checked against primary sources. |
| `national_deal_list/` | **Current deal list for the whole country:** 292 rows, 156 of them in the main sample. |
| `utility_panel/` | Utility-state-year panel for 2001-2025 (96,399 rows) with parent companies, state reform and market concentration; a column dictionary; the deal-to-EIA-ID crosswalk. |
| `parent_companies/` | Who controlled each electric utility each year, 1994-2025, from FERC Form 1 page 102. |
| `new_deals/` | November 2026 lists of deals beyond the starter brief. Superseded by `national_deal_list/` as the deal list; kept for its extra columns and because the crosswalk uses its IDs. |

Each data folder has its own README with sources, main columns and known gaps. Data as of 2026-12-27.

## How the files join
- Deals to utilities: `utility_panel/deal_eia_crosswalk_v2.csv` (`deal_key` to EIA `utility_id`).
- Parents to the panel: already merged in as the `parent_*` columns, on `utility_id_eia` and `year`.

## Open coding questions
1. **ALLETE and AES:** `D->F (partial)` in the deal lists, but coded as US-controlled (ALLETE already in the parent table; AES closed after it ends). ALLETE is 40% Canadian; AES is 43.375% Swedish and Qatari.
2. **Duquesne Light:** no majority holder since 2011. Coded by the largest holder.
3. **Spin-offs** (Portland General 2006, ONE Gas 2014): counted as deals.
4. **Puget 2019:** coded as a change from Australian to Canadian control.
5. **Water utilities and Pine Tree Power:** kept in the file but not counted.

## `original_49_deals/`

| File | What it is |
|---|---|
| `deals_seed.csv` | The original 49-deal list that came with the brief. Kept unchanged for reference. |
| `deals_verified.csv` | **Verified version of the same 49 rows.** The seed columns plus 13 more, including `source_type`, `flag`, `count_in_stats`, `open_question`, `control_changed`, `foreign_control_after`, `foreign_stake_after_pct`, `owner_type` and `sector`. |
| `changelog.md` | Corrections to the seed list with sources, known gaps, and how the counts compare with the brief. |

### How to read `deals_verified.csv`
- `verified`: `Y` (45 rows) means a primary document (SEC filing, FERC or state PUC order, or the company's closing release) supports the closing or decision date. `partial` (4 rows) means the year is supported but not the exact day, or only a secondary source was found.
- `count_in_stats = N` marks 6 rows that stay in the file but are left out of all counts: the 5 water utility rows (Aquarion and American Water) and Pine Tree Power (a ballot measure, not a deal). `open_question` gives the reason and the open question for each.
- Counting only `count_in_stats = Y`: 40 completed electric/gas deals (25 D→F, 5 F→D, 5 F→F, 3 D→F minority stakes, 2 D→F partial: ALLETE and AES) and 3 blocked (Avista, PNM, Kentucky Power). None are pending; AES closed on 2026-12-02. All 43 are verified `Y`.
- For blocked deals, `close_date` is the termination date; the regulator's decision date is in `notes`.
- Main corrections to the seed are listed in `changelog.md` (e.g. Aquarion → Macquarie closed 2007 not 2006, Duquesne/GIC 2011 not 2010, Puget's buyers were Australian and Canadian with no Dutch investor, New Mexico Gas → Bernhard has closed, SEMCO's seller was a US PE fund).
