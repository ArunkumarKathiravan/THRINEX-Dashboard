# THRINEX Analytics

[Sales dashboard](https://arunkumarkathiravan.github.io/THRINEX-Dashboard/) · [Customer segmentation](https://arunkumarkathiravan.github.io/THRINEX-Dashboard/segmentation.html) · [Predictive Analytics](https://arunkumarkathiravan.github.io/THRINEX-Dashboard/forecast.html)

## Customer segmentation

Open `segmentation.html` to explore 240 synthetic customers, import your own CSV, choose 2–6 clusters, and export customer assignments. The browser implements K-means with standardized features, eight deterministic restarts, an elbow plot and silhouette evaluation. All imports stay in the browser. The default groups customers by annual spend, order count and days since purchase. Demographics can optionally be included.

Required CSV columns: `customer_id,age,income,annual_spend,orders,recency_days,category`. Use `customers-sample.csv` as a template. Income and spend are in USD. Upload 6–1,000 rows with unique IDs and complete numeric values. The customer table shows up to 100 rows; export includes all rows.

The Python companion uses pandas and scikit-learn:

```sh
pip install -r requirements.txt
python segment_customers.py customers-sample.csv --clusters 4
```

Add `--demographics` to include age and income. Outputs are `customer-segments.csv` and `segment-profiles.csv`. Browser and Python results may differ due to initialization and restart settings. Segment IDs are arbitrary. Synthetic data and campaign suggestions are educational examples, not validated business conclusions.

Reference: [Customer Segmentation Using Machine Learning (K-Means Clustering)](https://youtu.be/-LGwdrajMZ0). The project uses the general K-means approach; it is not a transcript reproduction.

## Sales dashboard

`index.html` provides sales KPIs, revenue charts, filters and CSV/Excel import. Excel parsing loads SheetJS from a CDN. Sample sales and customer datasets are separate educational datasets.

## Predictive Analytics

Open `forecast.html` to forecast monthly revenue using a straight-line regression. The page fills missing calendar months with zero, holds the latest 20% of months out of training (at least three where possible), and reports MAE and WAPE on that test period. Choose a 3, 6 or 12 month forecast horizon. Import a CSV with `date,revenue` columns or use the included sample. Input is processed in the browser. A shaded range is estimated from test errors and is not a formal confidence interval.

Run the companion Python model with `pip install -r requirements.txt` and `python forecast_sales.py monthly-sales-sample.csv --horizon 6`. It uses pandas and scikit-learn and writes `sales-forecast.csv`.

## Hosting

Static HTML, CSS and JavaScript served by GitHub Pages from the root of `main`. No build step or backend is needed.

## Data Cleaning & Reporting

Open cleaning.html to import sales CSV data, normalize formats, remove exact duplicates, reject invalid essential fields and download cleaned data and a visual HTML report. Run python clean_report.py cleaning-sample.csv --output reports for repeatable automation with no external dependencies. No scheduled task is configured. Sample input is synthetic.
