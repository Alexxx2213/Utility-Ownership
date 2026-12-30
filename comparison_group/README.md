# Comparison group

To see whether a foreign owner matters, a foreign purchase has to be compared with something. We keep three groups apart:

| Group | Why we need it | Price data 3+ years before and after | Reliability data 3+ years before and after |
|---|---|---|---|
| Deals with a foreign owner on either side | What we want to measure | 20 of 30 | 7 of 30 |
| Deals between US owners | Shows what a change of owner does by itself | 24 of 47 | 8 of 47 |
| Utilities never sold | Shows what would have happened without a deal | 63 of 70 utilities | 67 of 70 utilities |

For the last row, the test is price data in at least 20 years and reliability data in at least 7 years.

## Files

- `deals_and_data.csv`: the 77 electric and transmission deals of the main sample, their EIA utility IDs, and how many years of data each has before and after.
- `never_sold_utilities.csv`: 70 US-owned utilities with at least 10,000 customers that did not change owner in 2001-2025.

## Columns that need care

- `retail_choice`: Y if most customers around the time of the deal could choose their supplier. Prices then cover only customers who stayed with the utility, so compare Y with Y and N with N.
- `comparison_never_sold`: how many never-sold utilities can be compared with this deal. They have price data in every year from three before to three after, the same `retail_choice`, and a parent that bought no other utility in those years.
- `comparison_not_sold_in_window`: the same, but also counting utilities that were sold at another time.
- `rate_freeze`: whether the approval of the deal froze or limited rates. `Not checked` covers deals before 2004 and after 2022.
- `parent_bought_another_utility`: years in which the parent bought another utility. Leave the utility out around those years.
- `foreign_minority_stake`: a foreign investor holds a stake without control.

## Limits

- Deals with fewer than three years on one side cannot be used. The panel starts in 2001, so this rules out the deals of 2001-2003.
- 10 of the 47 deals between US owners have no electric customers of their own (transmission lines or gas only).
- One deal can cover several utilities, and Pike County Light & Power and Cap Rock Energy each appear in two deals.
- A new EIA ID after a merger breaks the series. Illinois Power ends in 2009, and NSTAR's four companies become one in 2007.
