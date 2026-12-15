# Freelance Analytics Project: Discount & Profit Analysis

**Two-line summary:** Analysed 6,000 orders from a synthetic Indian online retailer using SQL and Python to see how discounts affect profit.
Result: discounts of 20%+ give 16% of revenue but only 8% of profit, so I recommend capping discounts in low-margin categories.

## Sections
1. [Full report](REPORT.md): problem, method, findings, recommendations
2. [SQL queries](sql/queries.sql): monthly trend, margin by discount, window functions
3. [Analysis script](analysis.py): reproducible pipeline (`pip install pandas numpy matplotlib`, then `python analysis.py`)
4. [Charts](charts/) and [query outputs](outputs/)
5. [LinkedIn post](linkedin/): image and caption

## Folder structure
```
data/orders.csv      synthetic dataset (seed 42)
sql/queries.sql      5 SQL queries
analysis.py          cleaning, KPIs, charts, report
charts/              PNG charts
outputs/             CSV results of SQL queries
linkedin/            post image + caption
REPORT.md            full write-up
```
> Data is synthetic. To use real data, replace `data/orders.csv` with a Kaggle / data.gov.in dataset with the same columns.
