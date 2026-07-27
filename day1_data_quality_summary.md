# Day 1 - Data Quality Summary

## Files Loaded

| File | Rows | Columns | Duplicate Rows | Columns with Nulls |
|------|------|---------|-----------------|----------------------|
| 01_fund_master.csv | 40 | 15 | 0 | None |
| 02_nav_history.csv | 46000 | 3 | 0 | None |
| 03_aum_by_fund_house.csv | 90 | 5 | 0 | None |
| 04_monthly_sip_inflows.csv | 48 | 6 | 0 | yoy_growth_pct |
| 05_category_inflows.csv | 144 | 3 | 0 | None |
| 06_industry_folio_count.csv | 21 | 6 | 0 | None |
| 07_scheme_performance.csv | 40 | 19 | 0 | None |
| 08_investor_transactions.csv | 32778 | 13 | 0 | None |
| 09_portfolio_holdings.csv | 322 | 8 | 0 | None |
| 10_benchmark_indices.csv | 8050 | 3 | 0 | None |

## AMFI Code Validation

- Unique codes in fund_master: **40**
- Unique codes in nav_history: **40**
- Codes missing from nav_history: **0**

## Notes / Anomalies

- `04_monthly_sip_inflows.csv`: `yoy_growth_pct` has nulls for the first 12 months (Jan-Dec 2022) — expected, since a YoY figure needs a prior-year baseline that doesn't exist yet for those months.
- Date columns stored as text (object/str) instead of datetime in several files: `transaction_date` (08_investor_transactions), `portfolio_date` (09_portfolio_holdings), `date` (10_benchmark_indices), and `launch_date` (01_fund_master). Convert with `pd.to_datetime()` before any time-series analysis.
- No duplicate rows and no unexpected nulls found in any of the 10 files beyond the YoY case above — data is clean overall.
- All AMFI codes cross-checked cleanly across files: `08_investor_transactions.csv` amfi_code values all match `01_fund_master.csv` (40/40), same as the core fund_master vs nav_history check above.
- `07_scheme_performance.csv` uses the column name `risk_grade` while `01_fund_master.csv` uses `risk_category` for the same concept — worth standardizing to one name during Day 2 cleaning/merging.