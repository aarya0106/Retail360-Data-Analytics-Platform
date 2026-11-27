# Retail360 — Technical Project Report

## 1. Architecture & Workflow
Retail360 integrates four analytics layers:
1. **Python ETL & Statistical Segmentation (`python/analyze_retail.py`)**: Validates schemas, removes duplicates, audits date integrity, computes executive/monthly/category/product/regional KPIs, assigns quartile RFM scores, and generates charts.
2. **Relational SQL Warehouse (`sql/01_schema.sql` – `03_advanced_analysis.sql`)**: Normalized MySQL schema with foreign keys, indexes, `HAVING` filters, `INNER JOIN` cohort aggregations, CTEs, `LAG()` MoM growth, and `DENSE_RANK()` category rankings.
3. **Excel Financial Model (`reports/Retail360_Analysis_Workbook.xlsx`)**: 9-tab workbook with `SUMIF`/`COUNTIF` audit formulas, conditional formatting color scales, frozen headers, auto-filters, and embedded native charts.
4. **Interactive BI Dashboards (`reports/Retail360_Interactive_Dashboard.html` & `Retail360.pbix`)**: Zero-server Plotly dashboard and Power BI report theme + DAX library.

## 2. Data Quality Audit Log
- Raw orders: 1,500 | Duplicate `order_id`: 0 | Missing values: 0
- Raw customers: 770 | Duplicate `customer_id`: 0 | Active buyers with >=1 delivered order: 738
- Synthetic data artifact flagged: 734 orders have `order_date < signup_date` (preserved for demonstration continuity and documented in audit logs).
