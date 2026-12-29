# National deal list

US electric and gas utility ownership deals: 292 rows. It combines the 150 rows of `new_deals/all_deals_combined.csv` with 142 added rows. **Use this list instead of the one in `new_deals/`.**

| File | What it is |
|---|---|
| `national_deal_list.csv` | The list, one row per deal (292 rows, 22 columns) |
| `national_deal_list.xlsx` | The same list in sheet `All_deals`, plus `Coverage` (counts), `EEI_crosscheck` and `Gas_companies` |

`deal_id` 1-49 are the original deals. IDs 1-150 equal `combined_id` in `new_deals/all_deals_combined.csv`. IDs starting with N are the added rows.

## Main columns
- `scope` decides whether a row counts. **The main sample is `core`: 156 changes of control of a whole company, completed in 2001 or later.**

| `scope` | Rows | Meaning |
|---|---|---|
| `core` | 156 | Main sample |
| `pre2001` | 50 | Completed in 2000 or earlier |
| `blocked` | 32 | Failed or withdrawn |
| `partial` | 20 | Minority stake or part of a service area |
| `form` | 11 | Investor-owned to or from co-op or public |
| `micro` | 11 | Fewer than 5,000 customers |
| `excluded` | 6 | Water utilities, duplicates |
| `pending` | 6 | Not closed |

- `direction`: D = US owner, F = foreign owner. `D->F (partial)` means a foreign investor holds a large stake but the controlling party is coded as US.
- `source_tier` (added rows): `primary` = SEC filing, regulator document or company release was opened; `list` = only in an EEI, EIA or FERC list; `dataset` = only in FERC Form 1 or EIA-861; `news` = press only. Rows 1-150 are marked `checked earlier` or `partly checked earlier`; their verification status is in the `verified` column of `new_deals/all_deals_combined.csv`.

## Sources
SEC filings, company releases, FERC section 203 orders, the EEI deal table for 2000-2025, EIA merger tables, FERC Form 1 page 102 and EIA-176. Where no document was found, `notes` says unverified or unconfirmed.

## Known gaps
- Deals under 5,000 customers are incomplete. Gas deals are covered less well than electric ones, because FERC section 203 does not apply to gas distribution.
- `source_tier = primary` does not mean every cell has a primary source; see `notes`.
- Many original rows have a blank `announce_date` here although `original_49_deals/deals_verified.csv` has it. For deals 1-49, take dates from that file.
- N20 (Delta Natural Gas) cites a Kentucky PSC case number instead of a link.

## Open coding questions
- **ALLETE (43) and AES (45)** are `D->F (partial)` here but US-controlled in `parent_companies/`.
- **Spin-offs:** Portland General 2006 (N64) and ONE Gas 2014 (N142) are counted as `core`, D->D.
- **Puget 2019 (57):** the largest holder moves from an Australian fund to Canadian pension funds; coded F->F.
- **Duquesne / GIC (22):** announcement date is 2010-09-29 here (stock exchange notice) and 2010-12-02 in `deals_verified.csv` (application to the Pennsylvania PUC).
- **Hawaii Gas 2003 (N09) and 2006 (51):** country of the owners.
- **N140, N141 and N138 (UniGas and West Texas Gas):** marked unconfirmed in `notes`.
