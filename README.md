# Foreign ownership of US electric and gas utilities

## What this project is about

US electric and gas utilities are sometimes sold to foreign owners, and sometimes sold back. The topic was introduced at our meeting on November 18, 2026. We want to answer two questions:

1. **How often** have utilities moved between US and foreign owners, and **where**?
2. **Does the owner matter** for prices, reliability, storm recovery, investment or regulation?

## What we have now

- **Question 1:** we have a first answer. Foreign owners were involved in 48 of the 158 ownership changes since 2001, and foreign control is highest in the Northeast.
- **Question 2:** no results yet. Price and reliability data are in the panel. Investment data (FERC Form 1, 1994-2025) are collected but not yet merged.
- **Data:** a national list of 294 deals, and two panels that show who owned each utility in each year: electric utilities from 2001 to 2025, and gas utilities from 1997 to 2025.

[Data](#data-we-use) · [What we did](#what-we-did-with-the-data) · [Panels](#the-panels) · [Statistics](#descriptive-statistics) · [Findings](#what-we-found) · [To discuss](#to-discuss) · [Files](#files) · [How to run](HOW_TO_RUN.md)

## Data we use

| Source | What we take from it |
|---|---|
| The 49 deals we started with | Starting point |
| SEC filings, FERC and state orders, company releases, EEI and EIA deal tables | Buyer, seller, stake, dates |
| EIA-861, 2001-2025 | Customers, sales, revenue by utility and state; reliability from 2013 |
| FERC Form 1, page 102 | Who controls each electric utility, by year |
| FERC Form 1, plant and operating costs | Investment by utility and year (not merged yet) |
| EIA-176, 1997-2025 | Gas customers, volumes, revenue by utility and state |
| State laws; EIA-860 and EIA-923 | Retail choice and market concentration |

Most EIA tables come through [PUDL](https://catalyst.coop/pudl/), a public project that cleans US energy data. All sources and download dates are in [`data/raw/`](data/raw).

## What we did with the data

1. **Checked the 49 deals.** All 43 that count now have a primary source, and we corrected seven facts ([list](original_49_deals)).
2. **Extended the list to the whole country.** It now has 294 deals. The main sample is the 158 since 2001 in which control of a whole company changed.
3. **Built two utility panels:** electric from EIA-861, gas from EIA-176.
4. **Added the owner of each utility in each year** and the owner's country. The electric panel also has the stake and the type of owner. Minority stakes are kept apart from control.
5. **Set up a comparison group:** deals between US owners, and utilities that were never sold ([details](comparison_group)).
6. **Computed the share of customers served by foreign-controlled utilities**, by state and year.

## The panels

| | [Electric panel](utility_panel) | [Gas panel](gas_panel) |
|---|---|---|
| One row is | one electric utility in one state in one year | one gas utility in one state in one year |
| Years | 2001-2025 | 1997-2025 |
| Outcomes | Average price, sales, customers, outage minutes and frequency (from 2013) | Average price, volumes, customers |
| Owner | Parent company, its country, foreign control yes or no, foreign minority stake | Owner, its country, foreign control yes or no |
| Setting | Retail choice in the state, market concentration | Not added yet |

Deals link to both panels through EIA utility IDs. Investment data are not merged yet, and there are no reliability data for gas.

## Descriptive statistics

**Deals.** The 158 deals in the main sample, by type of utility:

| Utility sold | Foreign owner involved | US owners only | Total |
|---|---|---|---|
| Electric | 16 | 18 | 34 |
| Electric and gas | 12 | 20 | 32 |
| Gas | 18 | 63 | 81 |
| Transmission | 2 | 9 | 11 |
| **Total** | **48** | **110** | **158** |

**Panels.** One observation is one utility in one state in one year. Companies that only resell electricity, and rows with no customers, are left out.

| | Observations (utility-state-years) | Mean | Std. dev. | 10th percentile | Median | 90th percentile |
|---|---|---|---|---|---|---|
| **Electric, 2001-2025** | | | | | | |
| Customers per utility | 78,551 | 46,350 | 252,091 | 295 | 3,900 | 44,758 |
| Residential price, cents per kWh | 58,605 | 11.0 | 5.7 | 6.8 | 10.3 | 14.6 |
| Outage minutes per customer, without major storms | 11,640 | 139 | 234 | 21 | 99 | 282 |
| Outage minutes per customer, with major storms | 12,914 | 333 | 863 | 27 | 151 | 653 |
| Outages per customer, without major storms | 10,660 | 1.2 | 1.0 | 0.3 | 1.0 | 2.4 |
| **Gas, 1997-2025** | | | | | | |
| Customers per utility | 44,615 | 46,494 | 244,974 | 5 | 800 | 50,998 |
| Residential price, dollars per thousand cubic feet | 37,120 | 11.6 | 4.6 | 6.6 | 11.0 | 17.4 |

Most utilities are small: the mean number of customers is far above the median. Outage data start in 2013. Prices are not adjusted for inflation.

**Who owns the utilities, 2025.** Prices and outage minutes are medians.

| | Observations (utility-state-years) | Customers (millions) | Residential price | Outage minutes, without major storms |
|---|---|---|---|---|
| **Electric** | | | cents per kWh | |
| Foreign-controlled | 24 | 10.2 | 22.3 | 109 |
| US investor-owned | 178 | 108.5 | 15.6 | 110 |
| Public and cooperative | 2,866 | 47.0 | 13.7 | 95 |
| **Gas** | | | dollars per thousand cubic feet | |
| Foreign-controlled | 33 | 12.0 | 13.7 | no data |
| US investor-owned | 147 | 62.1 | 15.0 | no data |
| Public, or owner not known | 1,328 | 6.2 | 13.4 | no data |

This table does not show the effect of foreign ownership. Of the 24 foreign-controlled electric observations, 11 are in New England and New York, where the median price of US investor-owned utilities is also high (27.5 cents). US investor-owned electric includes 27 small observations (0.1 million customers) with no parent company on record. Two small electric utilities with no ownership type are left out.

## What we found

### 1. Ownership changes by year

![Deals by year](figures/1_deals_by_year.png)

- Since 2001 there were 158 deals in which control of a whole company changed. In 48 of them at least one owner was foreign.
- Of the 48, 29 went from US to foreign owners, 10 from foreign to US owners, and 9 from one foreign owner to another.
- Sales to foreign owners were most frequent from 2011 to 2016. Since 2019, most foreign-involved deals are sales back to US owners or between foreign owners.

The 29 include ALLETE and AES, which went to US-led groups with foreign members. Five more utilities were sold to foreign owners before 2001: Vermont Gas (1986), PacifiCorp (1999), and NEES, Eastern Utilities and LG&E (2000).

### 2. Where foreign-controlled utilities are, 2025

![Map of foreign-controlled share](figures/2_map_foreign_share_2025.png)

- Nationally, 6% of electric customers have a foreign-controlled utility.
- The share is highest in Maine (96%), Vermont (71%), Massachusetts (42%) and New York (39%).
- Outside the Northeast, Washington (33%), Arizona (16%) and Louisiana (12%) stand out. Most states have none.
- Gray means no foreign-controlled electric utility in 2025. Minority stakes and gas utilities are not shown.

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

### 6. Gas utilities

![Gas customers by country of the foreign owner](figures/6_gas_foreign_owners.png)

- 15% of gas customers had a foreign-controlled utility in 2025, compared with 6% of electric customers.
- There are two large steps: 2007, when National Grid (UK) bought KeySpan, and 2024, when Enbridge (Canada) bought gas utilities mainly in Ohio, Utah and North Carolina.
- In 2025 the share was above 60% in DC, Vermont, Utah, Alaska, New Mexico, New Hampshire, New York, Washington, Massachusetts and Connecticut.

SEMCO in Michigan reported no customers for 2022, so that year is about 0.3 million too low.

### 7. Foreign purchases that failed

| Year | Utility | Foreign buyer | What happened |
|---|---|---|---|
| 2007 | NorthWestern Energy | Babcock & Brown (Australia) | Rejected by Montana regulators |
| 2011 | Central Vermont Public Service | Fortis (Canada) | Lost to another Canadian buyer, Gaz Métro |
| 2018 | Avista | Hydro One (Canada) | Rejected by Washington regulators |
| 2021 | PNM | Avangrid / Iberdrola (Spain) | Rejected by New Mexico regulators |
| 2022 | Kentucky Power | Algonquin (Canada) | Denied by FERC, ended in 2023 |

## To discuss

### 1. Which deals can we use to measure effects?

![Years of data around each deal](figures/7_usable_deals.png)

- Price data cover 2001-2025. Reliability data start in 2013.
- With at least three years of data before and after the deal, there are 20 foreign-involved electric deals for prices and 7 for reliability.
- For gas prices there are 27 foreign-involved deals. The gas data start in 1997, so they also cover the deals of 2001-2003.

What we can compare them with:

| Group | Electric prices | Electric reliability | Gas prices |
|---|---|---|---|
| Foreign-involved deals | 20 | 7 | 27 |
| Deals between US owners | 24 | 8 | 65 |
| US-owned utilities never sold | 63 | 67 | 41 |

Some deals cover both an electric and a gas utility, so they count in both columns.

- **Retail choice:** in 7 of the 20 electric deals, most customers could choose their supplier, and only 9 to 19 never-sold utilities are comparable. For the other 13 there are 39 to 46. Where customers can choose, the average price covers only those who stayed with the utility.
- **Rate freezes:** the approval froze or limited rates in 10 of the 20 foreign-involved electric deals and 5 of the 24 between US owners. Terms were not found for some deals.

### 2. What counts as foreign, and what counts as a deal?

![Customers affected by each open question](figures/8_open_questions.png)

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

- Gas deals are less complete than electric ones. The owner is known for utilities that serve 92% of gas customers. Another 7% are served by public systems, and under 1% by companies whose owner we have not found.
- Gas prices cover customers who buy their gas from the utility. They cannot be compared where most customers choose another supplier, as in Georgia and Ohio.
- 36 of the 158 deals have no announcement date yet.
- Average prices in New England cannot be compared over time, because the reporting rules changed.
- US foreign shares for 2004-2012 are slightly too high, because large Texas wires companies have no customer counts for those years.

## Not started yet

| What | Why it matters | Where the data are |
|---|---|---|
| Hourly electricity use by PJM zone | Lets us weigh foreign ownership by electricity used, not only by customers | [PJM Data Miner](https://www.pjm.com/markets-and-operations/etools/data-miner-2), free account needed; [EIA hourly data](https://www.eia.gov/electricity/930-content/about.html) by PJM subregion from July 2018 |
| Results of state rate cases | Shows what each utility asked for and what the state allowed, before and after a sale | State commission dockets, or the S&P rate case database (subscription) |

## Files

To rebuild the panels from the raw data, follow [HOW_TO_RUN.md](HOW_TO_RUN.md). It takes a few minutes.

| Folder | Open this first |
|---|---|
| [`national_deal_list/`](national_deal_list) | `national_deal_list.xlsx`: all 294 deals |
| [`utility_panel/`](utility_panel) | `electric_panel_main_columns.csv`: the electric panel, 21 main columns, opens in Excel. Filter `in_pjm` = `Y` for PJM |
| [`gas_panel/`](gas_panel) | `gas_panel_main_columns.csv`: the gas panel, 20 main columns, opens in Excel. `gas_deals_and_data.csv`: which gas deals have enough data |
| [`comparison_group/`](comparison_group) | `deals_and_data.csv`: which deals can be compared, and with how many utilities |
| [`data_summary/`](data_summary) | `README.md`: the descriptive statistics on this page |
| [`parent_companies/`](parent_companies) | `eia_utility_year_parents.csv`: the owner of each utility by year |
| [`original_49_deals/`](original_49_deals) | `deals_verified.csv`: the 49 deals we started with, checked |
| [`data/`](data) | `raw/`: the source files the panels are built from. `coding/`: our hand-made tables |
| [`notebooks/`](notebooks) | `run_all.ipynb`: rebuilds the panels, the owners and the shares, step by step |
| [`scripts/`](scripts) | The code behind each step, numbered in run order |
| [`figures/`](figures) | The charts on this page |
