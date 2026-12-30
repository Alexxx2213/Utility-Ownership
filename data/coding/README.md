# Hand-made tables

Every decision that is not in the raw data is in one of these tables. The scripts read them; nothing is hidden in the code except short lists with a comment.

| Files | Used in step | What they hold |
|---|---|---|
| `parent_rules.csv` | 3 | Text patterns that turn page 102 into a parent company. The first match wins |
| `parent_overrides.csv`, `parent_ownership_pct.csv` | 3 | Cases checked by hand, and ownership percentages |
| `parent_foreign_minority.csv`, `parent_fund_details.csv` | 3 | Foreign minority holders; managers and known investors of funds |
| `parent_review.csv`, `parent_corrections.csv` | 3 | Second check of inferred rows, and corrected cells with the reason |
| `ferc1_eia_links_by_hand.csv`, `texas_parent_links.csv`, `parents_without_form1.csv` | 3 | Links between FERC and EIA IDs, and owners of utilities that do not file Form 1 |
| `state_retail_choice.csv`, `state_reform_laws.csv`, `state_generation_policy.csv` | 5 | State reform by year, with sources. States not listed never had retail choice |
| `utility_choice_exceptions.csv`, `plant_owner_ids.csv` | 5 | Utilities outside the state rule; companies with two EIA IDs |
| `retail_seller_groups*.csv`, `generation_owner_*.csv` | 6 | Which sellers and plant owners belong to the same group, and from which year |
| `customer_count_fixes.csv`, `customer_count_flags.csv` | 7 | Known errors in EIA customer counts |
| `pjm_extra_utilities.csv`, `pjm_minority_stakes.csv` | 9 | PJM area and foreign minority stakes |
| `gas_foreign_control.csv`, `gas_duplicate_rows.csv` | 9, 11 | Foreign owners of gas utilities in the Northeast and PJM; rows counted twice by EIA |
| `gas_owner_spells.csv` | 11 | Owner of each gas company at the end of each year |
| `gas_deal_ids.csv` | 11 | EIA-176 company IDs for each deal |
| `gas_id_links.csv`, `gas_duplicate_customer_rows.csv` | 11 | Old and new IDs of the same company; years in which both report the same customers |

`first_year` and `last_year` are inclusive. An empty `last_year` means it still holds. Patterns are regular expressions.
