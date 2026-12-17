# Q4 2024 compared with Q4 2025

The sample contains 12,037 and 10,547 narratives in the two quarters. The [product](quarterly_product.csv) and [issue](quarterly_issue.csv) tables show shares of each full quarterly sample. The following observations inform case review, not staffing forecasts.

1. **Credit reporting moved in opposite directions across sources.** Its sample share fell from 66.2% to 52.9%. The official count rose 75.8%. Investigate narrative availability, mirror coverage and repeated templates before interpreting the difference. The decline was already visible before deduplication.
2. **Debt collection increased from 1,323 to 1,524.** Written notification complaints rose from 195 to 260. Check whether dispute instructions and proof of delivery are easy to find.
3. **Checking and savings increased from 819 to 985.** Account management contributed 141 of the 166 additional cases (434 to 575). Review account management cases for recurring access problems before changing support scripts.
4. **Card complaints increased from 789 to 907.** Statement purchase disputes rose from 208 to 286. Review dispute intake and measure repeat contacts per dispute.
5. **Money transfers increased from 276 to 508.** The broad “Other transaction problem” issue rose from 48 to 133. Manually label a sample to separate delays from reversals and other failures.

## Credit reporting reconciliation

| Stage | Q4 2024 | Q4 2025 |
| --- | ---: | ---: |
| Official complaints, all publication statuses for narrative text | 780,751 | 1,372,694 |
| Eligible mirror rows before deduplication | 186,787 | 152,134 |
| Sample after deduplication and selection | 7,969 | 5,581 |
| Confirmed by ID, product and date | 7,969 | 5,581 |

The [CFPB CSV](https://files.consumerfinance.gov/ccdb/complaints.csv.zip) retrieved December 17, 2026 lacked a narrative column. We filtered the exact product “Credit reporting or other personal consumer reports” by date received. Across all 24 months, two sampled records in July 2025 lacked an exact match. Their cause is unknown. The mirror is a separate snapshot. No inference about narrative consent rates is justified.

Rebuild with `python -m src.compare` and `python -m src.verify_cfpb`. The latter caches data/official.zip locally. The live export may change. [Monthly audit](credit_audit.csv) uses SHA-256 `d25d04ac475e88628b69767711b689e98ec475d3823ed47b04a0d74f231a5ab7`.
