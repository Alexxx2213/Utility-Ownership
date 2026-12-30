# Descriptive statistics

Made by `scripts/12_data_summary.py`. All numbers are also in `data_summary.csv`.

## Deals in the main sample

Control of a whole company changed, 2001 or later.

| Sector | A foreign owner on at least one side | US owners only | Total |
|---|---|---|---|
| Electric | 16 | 18 | 34 |
| Electric and gas | 12 | 20 | 32 |
| Gas | 18 | 63 | 81 |
| Transmission | 2 | 9 | 11 |
| **Total** | 48 | 110 | 158 |

## Electric panel, 2001-2025

One row is one utility in one state in one year. Outage data start in 2013.

| Variable | Observations (utility-state-years) | Mean | Std. dev. | 10th pct. | Median | 90th pct. |
|---|---|---|---|---|---|---|
| Customers per utility | 78,551 | 46,350 | 252,091 | 295 | 3,900 | 44,758 |
| Residential price, cents per kWh | 58,605 | 10.97 | 5.72 | 6.77 | 10.26 | 14.55 |
| Outage minutes per customer, without major events | 11,640 | 139.5 | 233.7 | 20.9 | 98.6 | 282.2 |
| Outage minutes per customer, with major events | 12,914 | 333.3 | 862.7 | 27.3 | 150.8 | 653.0 |
| Outages per customer, without major events | 10,660 | 1.24 | 1.04 | 0.28 | 1.03 | 2.35 |

## Gas panel, 1997-2025

One row is one company in one state in one year.

| Variable | Observations (utility-state-years) | Mean | Std. dev. | 10th pct. | Median | 90th pct. |
|---|---|---|---|---|---|---|
| Customers per utility | 44,615 | 46,494 | 244,974 | 5 | 800 | 50,998 |
| Residential price, dollars per thousand cubic feet | 37,120 | 11.62 | 4.61 | 6.57 | 10.96 | 17.35 |

## Electric utilities by owner, 2025

| Owner | Rows | Customers, million | Median residential price, cents per kWh | Median outage minutes, without major events |
|---|---|---|---|---|
| Foreign-controlled | 24 | 10.2 | 22.3 | 109 |
| US investor-owned | 178 | 108.5 | 15.6 | 110 |
| Public and cooperative | 2,866 | 47.0 | 13.7 | 95 |

## Gas utilities by owner, 2025

| Owner | Rows | Customers, million | Median residential price, dollars per thousand cubic feet |
|---|---|---|---|
| Foreign-controlled | 33 | 12.0 | 13.7 |
| US-controlled | 147 | 62.1 | 15.0 |
| Public, or owner not known | 1,328 | 6.2 | 13.4 |

## How to read this

- Most utilities are small, so the mean is far above the median.
- Prices are in current dollars and cover customers who buy from the utility.
- A few reported outage values are extreme, so the median is the safer number.
- The owner tables describe the groups. They do not show an effect of foreign ownership. Many foreign-controlled electric utilities are in New England and New York, where US-controlled utilities also charge more than elsewhere.
