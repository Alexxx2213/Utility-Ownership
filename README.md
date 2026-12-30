# Foreign ownership of US electric and gas utilities

## What this project is about

US electric and gas utilities are sometimes sold to foreign owners, and sometimes sold back. The topic was introduced at our meeting on November 18, 2026. We want to answer two questions:

1. **How often** have utilities moved between US and foreign owners, and **where**?
2. **Does the owner matter** for prices, reliability, storm recovery, investment or regulation?

## What we have now

- **Question 1:** we have a first answer. Foreign owners were involved in 47 of the 156 ownership changes since 2001, and foreign control is highest in the Northeast.
- **Question 2:** no results yet. Price and reliability data are in the panel. Investment data (FERC Form 1, 1994-2025) are collected but not yet merged.
- **Data:** a national list of 292 deals, and a panel of every electric utility from 2001 to 2025 that shows who owned it.

[Data](#data-we-use) · [What we did](#what-we-did-with-the-data) · [Panel](#the-panel) · [Findings](#what-we-found) · [To discuss](#to-discuss) · [Files](#files) · [How to run](HOW_TO_RUN.md)

## Data we use

| Source | What we take from it |
|---|---|
| The 49 deals we started with | Starting point |
| SEC filings, FERC and state orders, company releases, EEI and EIA deal tables | Buyer, seller, stake, dates |
| EIA-861, 2001-2025 | Customers, sales, revenue by utility and state; reliability from 2013 |
| FERC Form 1, page 102 | Who controls each electric utility, by year |
| FERC Form 1, plant and operating costs | Investment by utility and year (not merged yet) |
| EIA-176 | Gas customers |
| State laws; EIA-860 and EIA-923 | Retail choice and market concentration |

Most EIA tables come through [PUDL](https://catalyst.coop/pudl/), a public project that cleans US energy data. All sources and download dates are in [`data/raw/`](data/raw).

## What we did with the data

1. **Checked the 49 deals.** All 43 that count now have a primary source, and we corrected seven facts ([list](original_49_deals)).
2. **Extended the list to the whole country.** It now has 292 deals. The main sample is the 156 since 2001 in which control of a whole company changed.
3. **Built a utility panel** from EIA-861.
4. **Added the owner of each utility in each year**, with the owner's country, stake and type. Minority stakes are kept apart from control.
5. **Set up a comparison group:** deals between US owners, and utilities that were never sold ([details](comparison_group)).
6. **Computed the share of customers served by foreign-controlled utilities**, by state and year.

## The panel

One row is **one electric utility in one state in one year**, 2001-2025: 96,399 rows. Each row has

- **outcomes:** average price, sales, customers, outage minutes and frequency (from 2013);
- **owner:** parent company, its country, foreign control yes or no, foreign minority stake;
- **setting:** retail choice in the state and market concentration.

Deals link to the panel through EIA utility IDs. Gas utilities are not in the panel, and investment data are not merged yet.

## What we found

### 1. Ownership changes by year

![Deals by year](figures/1_deals_by_year.png)

- Since 2001 there were 156 deals in which control of a whole company changed. In 47 of them at least one owner was foreign.
- Of the 47, 29 went from US to foreign owners, 10 from foreign to US owners, and 8 from one foreign owner to another.
- Sales to foreign owners were most frequent from 2011 to 2016. Since 2019, most foreign-involved deals are sales back to US owners or between foreign owners.

The 29 include ALLETE and AES, which went to US-led groups with foreign members. Five more utilities were sold to foreign owners before 2001: Vermont Gas (1986), PacifiCorp (1999), and NEES, Eastern Utilities and LG&E (2000).

### 2. Where foreign-controlled utilities are, 2025

![Map of foreign-controlled share](figures/2_map_foreign_share_2025.png)

- Nationally, 6% of electric customers have a foreign-controlled utility.
- The share is highest in Maine (96%), Vermont (71%), Massachusetts (42%) and New York (39%).
- Outside the Northeast, Washington (33%), Arizona (16%) and Louisiana (12%) stand out. Most states have none.

### 3. Who the foreign owners are

![Customers by country of the foreign owner](figures/3_foreign_owners.png)

- Foreign-controlled utilities served 4 million electric customers in 2001 and 10 million in 2025.
- UK owners had the most customers until 2020. Canadian owners have had the most since 2021.
- Spanish ownership is one company, Iberdrola, from 2008. Australian ownership is Macquarie-led funds, from 2007.

For fund groups, the country is that of the largest holder.

### 4. New England and New York over time

![New England and New York](figures/4_new_england.png)

- New England rose from 28% in 2001 to 44% in 2015, then fell to 38% in 2022, when Rhode Island's utility was sold to a US company.
- New York rose from 0% to 39%.
- Rhode Island fell from 99% to 0% in 2022. Massachusetts and New Hampshire hardly changed.

### 5. PJM over time

PJM is the power grid region that covers all or part of 13 states, from New Jersey to Illinois, and DC.

![PJM](figures/5_pjm.png)

- **Top:** 2% of electric customers have a foreign-controlled utility. This is one company, Duquesne Light.
- **Middle:** foreign investors own minority stakes, without control, in companies that serve the areas of 20% of electric customers. There were none before 2022. The stakes are mostly in transmission companies.
- **Bottom:** 18% of gas customers had a foreign-controlled utility in 2024. The small drop in 2021 is the sale of Mountaineer Gas to a US company.

### 6. Foreign purchases that failed

| Year | Utility | Foreign buyer | What happened |
|---|---|---|---|
| 2007 | NorthWestern Energy | Babcock & Brown (Australia) | Rejected by Montana regulators |
| 2011 | Central Vermont Public Service | Fortis (Canada) | Lost to another Canadian buyer, Gaz Métro |
| 2018 | Avista | Hydro One (Canada) | Rejected by Washington regulators |
| 2021 | PNM | Avangrid / Iberdrola (Spain) | Rejected by New Mexico regulators |
| 2022 | Kentucky Power | Algonquin (Canada) | Denied by FERC, ended in 2023 |

## To discuss

### 1. Which deals can we use to measure effects?

![Years of data around each deal](figures/6_usable_deals.png)

- Price data cover 2001-2025. Reliability data start in 2013.
- With at least three years of data before and after the deal, there are 20 foreign-involved electric deals for prices and 7 for reliability.

What we can compare them with:

| Group | For prices | For reliability |
|---|---|---|
| Foreign-involved deals | 20 | 7 |
| Deals between US owners | 24 | 8 |
| US-owned utilities never sold | 63 | 67 |

- **Retail choice:** in 7 of the 20 deals, most customers could choose their supplier, and only 9 to 19 never-sold utilities are comparable. For the other 13 there are 39 to 46. Where customers can choose, the average price covers only those who stayed with the utility.
- **Rate freezes:** the approval froze or limited rates in 10 of the 20 foreign-involved deals and 5 of the 24 between US owners. Terms were not found for some deals.

### 2. What counts as foreign, and what counts as a deal?

![Customers affected by each open question](figures/7_open_questions.png)

- Minority stakes concern the most customers: 5.7 million through FirstEnergy and AEP, and 3.0 million through Duke Energy.
- For comparison, 10.2 million customers have a foreign-controlled utility today.

| Question | Deals concerned | Now |
|---|---|---|
| Do minority stakes count as foreign? | FirstEnergy, AEP, Duke Energy | Not counted, shown separately |
| Which country is a fund group? | AES, ALLETE, Duquesne Light | AES and ALLETE: US. Duquesne Light: Singapore |
| Is a new largest holder a deal? | Puget Sound Energy, 2019 | Counted |
| Is a spin-off a deal? | Portland General, 2006; ONE Gas, 2014 | Counted |
| Do we keep the water deals and Pine Tree Power? | Six rows of the first list | Not counted |

### 3. Known gaps

- Gas deals are less complete than electric ones.
- 36 of the 156 deals have no announcement date yet.
- Average prices in New England cannot be compared over time, because the reporting rules changed.
- US foreign shares for 2004-2012 are slightly too high, because large Texas wires companies have no customer counts for those years.

## Not started yet

| What | Why it matters | Where the data are |
|---|---|---|
| Hourly electricity use by PJM zone | Lets us weigh foreign ownership by electricity used, not only by customers | [PJM Data Miner](https://www.pjm.com/markets-and-operations/etools/data-miner-2), free account needed; [EIA hourly data](https://www.eia.gov/electricity/930-content/about.html) by PJM subregion from July 2018 |
| Results of state rate cases | Shows what each utility asked for and what the state allowed, before and after a sale | State commission dockets, or the S&P rate case database (subscription) |

## Files

To rebuild the panel from the raw data, follow [HOW_TO_RUN.md](HOW_TO_RUN.md). It takes a few minutes.

| Folder | Open this first |
|---|---|
| [`national_deal_list/`](national_deal_list) | `national_deal_list.xlsx`: all 292 deals |
| [`utility_panel/`](utility_panel) | `eia861_panel.parquet`: the panel. `column_dictionary.csv` explains the columns |
| [`comparison_group/`](comparison_group) | `deals_and_data.csv`: which deals can be compared, and with how many utilities |
| [`parent_companies/`](parent_companies) | `eia_utility_year_parents.csv`: the owner of each utility by year |
| [`original_49_deals/`](original_49_deals) | `deals_verified.csv`: the 49 deals we started with, checked |
| [`data/`](data) | `raw/`: the source files the panel is built from. `coding/`: our hand-made tables |
| [`notebooks/`](notebooks) | `run_all.ipynb`: rebuilds the panel, the owners and the shares, step by step |
| [`scripts/`](scripts) | The code behind each step, numbered in run order |
| [`figures/`](figures) | The charts on this page |
