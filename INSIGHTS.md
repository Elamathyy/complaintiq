# What changed between the first quarters of 2025 and 2026?

The sample contracted from 16,515 to 4,289 narratives. These are published, filtered, deduplicated records. There is no customer denominator. A change in share alone cannot justify moving staff.

| Signal | Interpretation and action |
| --- | --- |
| Credit reporting fell from 9,358 to 88, down 54.61 percentage points of the sample. | This dominates the comparison. Check publication lag, product coding and source completeness before interpreting the drop. Excluding this category, the two totals are 7,157 and 4,201. |
| Debt collection rose 20.44 points despite falling from 1,654 to 1,306. | Attempts to collect debt not owed remained close to half the queue (763 to 631). Review debt verification scripts before increasing staffing. |
| Credit card complaints fell from 861 to 772, but disputed statement purchases rose from 213 to 255. | That issue rose from 24.7% to 33.0% within cards. Audit dispute intake and track repeat contacts per dispute. |
| Checking and savings fell from 1,391 to 834. Account management went from 715 to 465. | Within the queue, its share rose from 51.4% to 55.8%. Review a sample for recurring access problems before changing help content. |
| Mortgages rose from 256 to 292. Payment process complaints fell from 142 to 138. | Payment processing cannot explain the increase. Inspect the other issues, collectively up from 114 to 154, before targeting servicing changes. |

Reproduce with `python -m src.compare`. [Product counts](quarterly_product.csv) and [issue counts](quarterly_issue.csv) use all sampled records in each quarter as the percentage-point denominator. Within-product percentages above use the corresponding product count. [Monthly coverage](coverage.csv) shows eligible records before deduplication and the final sample. Continuous coverage does not establish stable reporting.
