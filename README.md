# Retail360 — Retail Business & Customer Intelligence Platform

![Retail360 Cover](assets/Retail360_Portfolio_Cover.png)

**End-to-End Data Analytics Portfolio Project | Python • SQL (MySQL) • Excel • Power BI • DAX • Plotly**

> **Data Transparency Disclosure:** This repository uses a **synthetic demonstration dataset** generated specifically for portfolio and educational purposes. Metrics do not represent real company financial performance.

---

## Business Problem & Objectives
Retail leadership needs a unified analytics platform to track revenue, gross margin, fulfillment leakage (cancellations and returns), product/category profitability, regional demand, and customer retention (RFM segmentation) across 2024–2025.

### Key Demonstration Metrics (2024–2025)
- **Delivered Revenue:** `$147,699.92` across **1,372 delivered orders** (`$107.65` AOV)
- **Delivered Profit:** `$43,263.03` (**29.29%** overall profit margin)
- **Active Customers:** **738** buyers segmented via Recency, Frequency & Monetary (RFM) quartiles
- **Fulfillment Leakage:** **5.27%** cancellation rate (79 orders) and **3.27%** return rate (49 orders)

---

## Folder Structure
```text
Retail360/
├── assets/                       # Portfolio cover banner
├── data/
│   ├── raw/                      # Synthetic orders_demo.csv & customers_demo.csv
│   └── processed/                # Cleaned orders, KPI summaries, RFM segments
├── docs/                         # DATA_DICTIONARY.md, BUSINESS_INSIGHTS.md, PROJECT_REPORT.md
├── powerbi/                      # DAX_measures.txt & Retail360_Theme.json
├── python/                       # analyze_retail.py, build_excel_workbook.py, build_html_dashboard.py
├── reports/
│   ├── charts/                   # High-resolution PNG charts
│   ├── screenshots/              # Dashboard preview images
│   ├── Retail360_Analysis_Workbook.xlsx
│   └── Retail360_Interactive_Dashboard.html
├── sql/                          # 01_schema.sql, 02_business_analysis.sql, 03_advanced_analysis.sql
├── Retail360.pbix                # Power BI starter file
├── requirements.txt
└── README.md
```

---

## Quickstart & Execution Commands
```bash
pip install -r requirements.txt
python python/analyze_retail.py
python python/build_excel_workbook.py
python python/build_html_dashboard.py
```
Open `reports/Retail360_Interactive_Dashboard.html` in any browser for interactive filtering, or open `reports/Retail360_Analysis_Workbook.xlsx` in Microsoft Excel.

---

## SQL & Power BI Setup
- **MySQL:** Execute `sql/01_schema.sql`, import `customers_demo.csv` then `orders_demo.csv`, and run `sql/02_business_analysis.sql` and `sql/03_advanced_analysis.sql`.
- **Power BI Desktop:** Load `orders_demo.csv`, `customers_demo.csv`, and `data/processed/customer_rfm.csv`, import `powerbi/Retail360_Theme.json`, and paste measures from `powerbi/DAX_measures.txt`.

---

## Limitations & Future Improvements
- **Limitations:** Synthetic dataset without tax, shipping fees, or marketing attribution costs; rule-based RFM quartiles rather than predictive churn modeling.
- **Future Roadmap:** Add automated `pytest` data validation suites, K-Means customer clustering, and incremental ETL orchestration.
