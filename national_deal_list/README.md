# National deal list

294 US electric and gas ownership deals, one row each. The `.xlsx` and `.csv` hold the same table.

**For analysis, keep `scope = core`:** 158 changes of control of a whole company, completed in 2001 or later.

| `scope` | Deals | Meaning |
|---|---|---|
| `core` | 158 | Main sample |
| `pre2001` | 50 | Completed before 2001 |
| `blocked` | 32 | Failed or withdrawn |
| `partial` | 20 | Minority stake or part of a service area |
| `form` | 11 | Investor-owned to or from co-op or public |
| `micro` | 11 | Fewer than 5,000 customers |
| `excluded` | 6 | Water utilities and one duplicate |
| `pending` | 6 | Not closed yet |

## Key columns
- `direction`: D = US owner, F = foreign owner. `D->F (partial)` = large foreign stake, but a US party controls.
- `customers_pre_total`: customers before the deal. Blank for 50 `core` deals.
- `source_tier`: best source for the row. `primary` = filing, regulator document or company release; `partial` = year supported, exact date not; `list` = EEI, EIA or FERC list; `dataset` = FERC Form 1 or EIA-861; `news` = press; `unverified` = closing not confirmed.

## Limits
- `announce_date` is missing for 36 `core` deals.
- Gas deals and deals under 5,000 customers are incomplete.
- Duquesne / GIC (deal 22): announced 2010-09-29 on the stock exchange; `original_49_deals/` uses the regulatory filing of 2010-12-02.

Sources: SEC filings, company releases, FERC orders, the EEI and EIA deal tables, FERC Form 1 and EIA-176.
