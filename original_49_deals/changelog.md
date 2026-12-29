# Corrections and sources: the original 49 deals

`deals_verified.csv` compared with `deals_seed.csv` (the list that came with the starter brief, unchanged). Status as of 2026-12-27.

## Verification standard
- `verified = Y`: a primary document supports the closing (or decision) date: an SEC filing, a FERC or state PUC order or docket, or the company's own closing release.
- `verified = partial`: the year is supported but the exact closing day is not, or the only source is secondary.
- For blocked deals, `close_date` holds the termination date; the regulator's decision date is in `notes`.
- Result: 45 rows Y, 4 partial. All 43 rows with `count_in_stats = Y` are Y.

## Corrections to the seed list
| Deal | Seed or brief | Verified value and source |
|---|---|---|
| 12 Aquarion → Macquarie | 2006 | **2007.** Announced 2006-02-24; NH PUC approval 2006-10-31 (DW 06-094, Order 24,691); Kelda reports completion in 2007. Exact day not found. |
| 16 Energy East → Iberdrola | | Closed 2008-09-16 (seller 8-K). |
| 17 American Water, exit of RWE | 2008 | **2009.** RWE sold its last shares in November 2009. The April 2008 IPO date is unverified. |
| 18 Puget Sound Energy | "Canadian and Dutch pensions" | **Australia/Canada, no Dutch investor.** FERC EC08-40-000: Macquarie funds 51.4% combined, CPPIB 28.1%, bcIMC 14.1%, AIMCo 6.3%. |
| 22 Duquesne Light, GIC stake | 2010, 29% | **2011, 28.95%.** PA PUC approval 2011-08-11; closed 2011-09-13 (ASX filing). |
| 25 SEMCO → AltaGas | seller "Public company" | Seller is **Continental Energy Systems LLC (Lindsay Goldberg, US private equity)**, which took SEMCO private on 2007-11-09 ([SEMCO 8-K](https://www.sec.gov/Archives/edgar/data/0000277158/000027715807000062/pr110907-acqdone.htm)). Announced 2012-02-01. Direction stays D→F; the owner before AltaGas was a domestic fund, not public shareholders. The 2007 deal is row F01 in `new_deals/domestic_mna_candidates.csv`. |
| 32 ITC | | Closed 2016-10-14 (ITC 10-K for 2016). |
| 40 Avangrid minority buyout | about 81.5% and 18.5% | Iberdrola held 81.6% and bought 18.4%. |
| 44 New Mexico Gas → Bernhard | approved | **Completed.** Bernhard release 2026-08-12; NM PRC final order 2026-07-30 (24-00266-UT). |
| 45 AES → GIP/EQT consortium | pending | **Completed 2026-12-02** ([company release](https://www.prnewswire.com/news-releases/aes-announces-completion-of-acquisition-by-a-consortium-led-by-global-infrastructure-partners-and-eqt-302955551.html)). |

Announcement dates also made exact: 31 (2015-09-04), 37 (2021-03-18), 38 (2021-11-07), 42 (2025-01-09), 43 (2024-05-06).

The FirstEnergy link in the brief is the 2024 sale of 30%. The 2022 sale of 19.9% closed on 2022-05-31 (SEC 8-K exhibit, cited on row 38).

## Seed values confirmed
- **1 Vermont Gas → Gaz Métro:** closed 1986-12-30. Gaz Métro bought 100% of Northern New England Energy Corp., the parent of VGS (VT PSB Docket 7213 order, Findings 1 and 12). Seller not identified.
- **5 Aquarion → Kelda (partial):** closed 2000-01-07 according to a company-history reference and Kelda's timeline. One history gives 1999, probably the announcement year. No primary document found.
- **26 New England Gas → Liberty:** seller Southern Union, an Energy Transfer subsidiary. Liberty took over Laclede's purchase rights. Announced 2013-02-11, closed 2013-12-20.

## Ownership stakes
- **45 AES:** GIP 36.625%, EQT 33.375%, CalPERS 20%, QIA 10%. GIP controls 56.625% including the CalPERS vehicle. Coded as US control with a 43.375% foreign minority.
- **43 ALLETE:** 60% GIP, 40% CPP Investments (rate case testimony).
- **42 AEP transmission:** KKR and PSP are 50/50, so the Canadian share is 9.95%.
- **13 / 22 Duquesne:** Macquarie sold its last 30.43% in 2016 to Three Rivers (PGGM two thirds, John Hancock one third). GIC was the largest holder from 2015 (31.01% against 30.43%).

## Blocked deals
- **46 Avista:** WUTC denied 2018-12-05; terminated 2019-01-23 with a US$103M fee.
- **47 PNM:** NM PRC rejected 2021-12-08 (20-00222-UT); terminated 2023-12-31.
- **48 Kentucky Power:** FERC denied in December 2022 (EC22-26-000); refiled 2023-02-13; terminated 2023-04-17.

## Rows left out of the counts
`count_in_stats = N` for 6 rows. The reason and the open question are in `open_question`.
- `flag = WATER`: rows 5, 10, 12, 17 and 34 (Aquarion three times, American Water twice), outside the electric and gas question.
- `flag = NOT_A_DEAL`: row 49, Pine Tree Power. Maine Question 3 failed on 2023-11-07 (69.74% No, 30.26% Yes, certified). It was a ballot measure, not a sale blocked by a regulator.

## Counts and how they compare with the brief
With `count_in_stats = Y`: **40 completed** electric and gas deals (25 D→F, 5 F→D, 5 F→F, 3 D→F minority stakes, 2 D→F partial: ALLETE and AES), **3 blocked**, none pending.

The brief gives about 40 deals (28 D→F, 7 F→D, 5 F→F). That is its Table 1 including New Mexico Gas. It includes the 5 water rows and excludes four PJM rows from Table 3 (FirstEnergy Transmission 2022 and 2024, AEP transmission 2025, Duquesne/GIC). The 43 completed rows in the seed list are Table 1 without New Mexico Gas (39 rows) plus those four.

## Docket numbers
FERC EC docket numbers are given for 34 deals, with the Federal Register document number in `docket_source`. Row 36 (EC19-80) was matched on applicant and date only. Gas-only rows 20, 25, 26 and 41 have none, because FERC section 203 does not cover gas distribution.

## Known gaps and open questions
- Not found: exact closing day of row 12 (2007), a primary source for row 5 (2000), announcement date of row 1 (1986).
- **Row 22, announcement date:** 2010-12-02 here (joint application to the PA PUC); the ASX announcement is dated 2010-09-29.
- **Row 45, country coding:** US control with a foreign minority, or foreign.
- **Row 17, date of control change:** the April 2008 IPO or the final sale in November 2009.
- **Row 41 (Dominion gas utilities)** is one row with three closings: East Ohio Gas 2024-03-06, Questar Gas 2024-05-31, PSNC 2024-09-30. `close_date` is the first.
