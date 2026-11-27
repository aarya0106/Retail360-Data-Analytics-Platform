from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
OUT_XLSX = ROOT / "reports" / "Retail360_Analysis_Workbook.xlsx"

NAVY_FILL = PatternFill("solid", fgColor="123C8C")
ZEBRA_FILL = PatternFill("solid", fgColor="F8FAFC")
WHITE_BOLD = Font(name="Aptos", size=11, bold=True, color="FFFFFF")
DARK_BOLD = Font(name="Aptos", size=11, bold=True, color="0F172A")
TITLE_FONT = Font(name="Aptos", size=16, bold=True, color="123C8C")
BODY_FONT = Font(name="Aptos", size=10, color="1E293B")
THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)


def style_table_sheet(ws, df: pd.DataFrame, currency_cols=None, pct_cols=None):
    currency_cols = set(currency_cols or [])
    pct_cols = set(pct_cols or [])
    ws.append(list(df.columns))
    for col_idx in range(1, len(df.columns) + 1):
        cell = ws.cell(1, col_idx)
        cell.fill = NAVY_FILL
        cell.font = WHITE_BOLD
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    for r_idx, row in enumerate(df.itertuples(index=False), start=2):
        for c_idx, val in enumerate(row, start=1):
            col_name = df.columns[c_idx - 1]
            if pd.isna(val):
                val = 0.0
            cell = ws.cell(r_idx, c_idx, value=val)
            cell.font = BODY_FONT
            cell.border = THIN_BORDER
            if r_idx % 2 == 0:
                cell.fill = ZEBRA_FILL
            if col_name in currency_cols:
                cell.number_format = "$#,##0.00"
            elif col_name in pct_cols:
                cell.number_format = '0.00"%"'

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}"
    for c_idx, col_name in enumerate(df.columns, start=1):
        max_len = max(len(str(col_name)), df[col_name].map(lambda x: len(str(x))).max())
        ws.column_dimensions[get_column_letter(c_idx)].width = min(max_len + 5, 32)


def build_workbook():
    raw_orders = pd.read_csv(RAW_DIR / "orders_demo.csv")
    cleaned_orders = pd.read_csv(PROC_DIR / "cleaned_orders.csv")
    rfm = pd.read_csv(PROC_DIR / "customer_rfm.csv")
    monthly = pd.read_csv(PROC_DIR / "monthly_kpis.csv")
    regional = pd.read_csv(PROC_DIR / "regional_performance.csv")
    category = pd.read_csv(PROC_DIR / "category_performance.csv")

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    ws_exec = wb.create_sheet("Executive Summary")
    ws_raw = wb.create_sheet("Raw Orders")
    ws_clean = wb.create_sheet("Cleaned Orders")
    ws_cust = wb.create_sheet("Customer Analysis")
    ws_month = wb.create_sheet("Monthly Performance")
    ws_reg = wb.create_sheet("Regional Performance")
    ws_cat = wb.create_sheet("Category Performance")
    ws_kpi = wb.create_sheet("KPI Calculations")
    ws_dash = wb.create_sheet("Dashboard")

    style_table_sheet(ws_raw, raw_orders, currency_cols=["unit_price", "revenue", "cost", "profit"])
    style_table_sheet(ws_clean, cleaned_orders, currency_cols=["unit_price", "revenue", "cost", "profit"], pct_cols=["profit_margin_pct"])
    style_table_sheet(ws_cust, rfm, currency_cols=["monetary", "total_profit", "avg_order_value"])
    style_table_sheet(ws_month, monthly, currency_cols=["revenue", "profit", "aov"], pct_cols=["profit_margin_pct", "mom_growth_pct"])
    style_table_sheet(ws_reg, regional, currency_cols=["revenue", "profit"], pct_cols=["profit_margin_pct"])
    style_table_sheet(ws_cat, category, currency_cols=["revenue", "profit"], pct_cols=["profit_margin_pct", "revenue_share_pct"])

    ws_month.conditional_formatting.add(
        f"G2:G{len(monthly)+1}",
        ColorScaleRule(start_type="min", start_color="F87171", mid_type="percentile", mid_value=50, mid_color="FDE047", end_type="max", end_color="4ADE80"),
    )
    ws_cat.conditional_formatting.add(
        f"F2:F{len(category)+1}",
        ColorScaleRule(start_type="min", start_color="F87171", mid_type="percentile", mid_value=50, mid_color="FDE047", end_type="max", end_color="4ADE80"),
    )

    ws_kpi["A1"] = "Retail360 — Dynamic Formula KPI Audit"
    ws_kpi["A1"].font = TITLE_FONT
    kpi_rows = [
        ("Metric", "Excel Formula", "Notes"),
        ("Total Records", "=COUNTA('Cleaned Orders'!A2:A1501)", "All valid orders"),
        ("Delivered Orders", '=COUNTIF(\'Cleaned Orders\'!K2:K1501,"Delivered")', "Completed orders"),
        ("Cancelled Orders", '=COUNTIF(\'Cleaned Orders\'!K2:K1501,"Cancelled")', "Cancelled orders"),
        ("Returned Orders", '=COUNTIF(\'Cleaned Orders\'!K2:K1501,"Returned")', "Returned orders"),
        ("Total Delivered Revenue", '=SUMIF(\'Cleaned Orders\'!K2:K1501,"Delivered",\'Cleaned Orders\'!L2:L1501)', "Net delivered sales"),
        ("Total Delivered Profit", '=SUMIF(\'Cleaned Orders\'!K2:K1501,"Delivered",\'Cleaned Orders\'!N2:N1501)', "Net delivered profit"),
        ("Profit Margin %", "=B9/B8", "Profit / Revenue"),
        ("Average Order Value (AOV)", "=B8/B5", "Revenue / Delivered Orders"),
        ("Cancellation Rate %", "=B6/B4", "Cancelled / Total Orders"),
        ("Return Rate %", "=B7/B4", "Returned / Total Orders"),
        ("Active Customers", "=COUNTA('Customer Analysis'!A2:A739)", "Customers with >=1 delivered order"),
    ]
    for r_idx, r_vals in enumerate(kpi_rows, start=3):
        for c_idx, val in enumerate(r_vals, start=1):
            cell = ws_kpi.cell(r_idx, c_idx, value=val)
            cell.border = THIN_BORDER
            if r_idx == 3:
                cell.fill = NAVY_FILL
                cell.font = WHITE_BOLD
            else:
                cell.font = DARK_BOLD if c_idx == 2 else BODY_FONT
        if r_idx in (8, 9, 11):
            ws_kpi.cell(r_idx, 2).number_format = "$#,##0.00"
        elif r_idx in (10, 12, 13):
            ws_kpi.cell(r_idx, 2).number_format = "0.00%"
        elif r_idx in (4, 5, 6, 7, 14):
            ws_kpi.cell(r_idx, 2).number_format = "#,##0"
    ws_kpi.column_dimensions["A"].width = 28
    ws_kpi.column_dimensions["B"].width = 22
    ws_kpi.column_dimensions["C"].width = 36

    ws_exec["A1"] = "Retail360 — Executive Summary (Synthetic Demonstration Data)"
    ws_exec["A1"].font = TITLE_FONT
    summary_items = [
        ("Delivered Orders", "='KPI Calculations'!B5", "#,##0"),
        ("Active Customers", "='KPI Calculations'!B14", "#,##0"),
        ("Delivered Revenue", "='KPI Calculations'!B8", "$#,##0.00"),
        ("Delivered Profit", "='KPI Calculations'!B9", "$#,##0.00"),
        ("Profit Margin %", "='KPI Calculations'!B10", "0.00%"),
        ("Average Order Value", "='KPI Calculations'!B11", "$#,##0.00"),
        ("Cancellation Rate %", "='KPI Calculations'!B12", "0.00%"),
        ("Return Rate %", "='KPI Calculations'!B13", "0.00%"),
    ]
    ws_exec["A3"], ws_exec["B3"] = "Key Performance Indicator", "Value"
    ws_exec["A3"].fill = ws_exec["B3"].fill = NAVY_FILL
    ws_exec["A3"].font = ws_exec["B3"].font = WHITE_BOLD
    for idx, (label, formula, num_fmt) in enumerate(summary_items, start=4):
        c1 = ws_exec.cell(idx, 1, value=label)
        c2 = ws_exec.cell(idx, 2, value=formula)
        c1.font, c2.font = BODY_FONT, DARK_BOLD
        c2.number_format = num_fmt
        c1.border = c2.border = THIN_BORDER
    ws_exec.column_dimensions["A"].width = 30
    ws_exec.column_dimensions["B"].width = 20

    ws_dash["A1"] = "Retail360 — Visual Analytics Dashboard"
    ws_dash["A1"].font = TITLE_FONT

    line_chart = LineChart()
    line_chart.title = "Monthly Revenue & Profit Trend"
    line_chart.style = 10
    line_chart.y_axis.title = "USD ($)"
    line_chart.width = 18
    line_chart.height = 10
    data_ref = Reference(ws_month, min_col=2, max_col=3, min_row=1, max_row=len(monthly) + 1)
    cats_ref = Reference(ws_month, min_col=1, min_row=2, max_row=len(monthly) + 1)
    line_chart.add_data(data_ref, titles_from_data=True)
    line_chart.set_categories(cats_ref)
    ws_dash.add_chart(line_chart, "A3")

    cat_chart = BarChart()
    cat_chart.type = "bar"
    cat_chart.title = "Revenue & Profit by Category"
    cat_chart.width = 16
    cat_chart.height = 10
    cat_data = Reference(ws_cat, min_col=2, max_col=3, min_row=1, max_row=len(category) + 1)
    cat_cats = Reference(ws_cat, min_col=1, min_row=2, max_row=len(category) + 1)
    cat_chart.add_data(cat_data, titles_from_data=True)
    cat_chart.set_categories(cat_cats)
    ws_dash.add_chart(cat_chart, "K3")

    reg_chart = BarChart()
    reg_chart.type = "col"
    reg_chart.title = "Regional Revenue Performance"
    reg_chart.width = 18
    reg_chart.height = 10
    reg_data = Reference(ws_reg, min_col=2, max_col=3, min_row=1, max_row=len(regional) + 1)
    reg_cats = Reference(ws_reg, min_col=1, min_row=2, max_row=len(regional) + 1)
    reg_chart.add_data(reg_data, titles_from_data=True)
    reg_chart.set_categories(reg_cats)
    ws_dash.add_chart(reg_chart, "A23")

    wb.save(OUT_XLSX)
    print(f"Saved polished 9-sheet Excel workbook to {OUT_XLSX}")


if __name__ == "__main__":
    build_workbook()
