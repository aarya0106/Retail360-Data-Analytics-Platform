"""
Retail360 - Business & Customer Intelligence Pipeline
Processes synthetic retail order and customer datasets, runs data quality checks,
computes executive/monthly/category/regional/product KPIs, performs RFM segmentation,
and exports processed CSVs + publication-grade charts.
"""

from pathlib import Path
import logging
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("Retail360")

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
CHARTS_DIR = ROOT / "reports" / "charts"

PALETTE = {
    "navy": "#123C8C",
    "blue": "#2563EB",
    "teal": "#00A6A6",
    "green": "#27AE60",
    "red": "#E74C3C",
    "slate": "#475569",
}


def load_and_validate_data() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Load raw CSVs, enforce types, check anomalies, and return cleaned DataFrames."""
    orders_path = RAW_DIR / "orders_demo.csv"
    customers_path = RAW_DIR / "customers_demo.csv"

    if not orders_path.exists() or not customers_path.exists():
        raise FileNotFoundError(f"Missing raw input files in {RAW_DIR}")

    orders = pd.read_csv(orders_path)
    customers = pd.read_csv(customers_path)

    audit = {
        "raw_orders": len(orders),
        "raw_customers": len(customers),
        "duplicate_orders": int(orders["order_id"].duplicated().sum()),
        "duplicate_customers": int(customers["customer_id"].duplicated().sum()),
        "missing_order_values": int(orders.isnull().sum().sum()),
        "missing_customer_values": int(customers.isnull().sum().sum()),
    }

    orders = orders.drop_duplicates(subset=["order_id"]).copy()
    customers = customers.drop_duplicates(subset=["customer_id"]).copy()

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    customers["signup_date"] = pd.to_datetime(customers["signup_date"], errors="coerce")

    invalid_dates = int(orders["order_date"].isnull().sum())
    audit["invalid_order_dates"] = invalid_dates
    orders = orders.dropna(subset=["order_date"])

    # Enrich orders with customer attributes
    df = orders.merge(customers, on="customer_id", how="left")
    audit["orphan_orders"] = int(df["city"].isnull().sum())
    audit["pre_signup_orders"] = int((df["order_date"] < df["signup_date"]).sum())

    # Derived time & financial columns
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["order_year"] = df["order_date"].dt.year
    df["order_quarter"] = df["order_date"].dt.to_period("Q").astype(str)
    df["profit_margin_pct"] = np.where(
        df["revenue"] > 0, (df["profit"] / df["revenue"] * 100).round(2), 0.0
    )

    logger.info(
        "Audit complete: %d orders, %d customers | Duplicates removed: %d | Pre-signup date flags: %d",
        len(df),
        len(customers),
        audit["duplicate_orders"],
        audit["pre_signup_orders"],
    )
    return df, customers, audit


def compute_rfm(delivered: pd.DataFrame, customers: pd.DataFrame, snapshot_date: pd.Timestamp) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary scores and behavioral customer segments."""
    rfm = (
        delivered.groupby("customer_id", as_index=False)
        .agg(
            recency_days=("order_date", lambda x: (snapshot_date - x.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
            total_profit=("profit", "sum"),
            avg_order_value=("revenue", "mean"),
        )
    )
    rfm["monetary"] = rfm["monetary"].round(2)
    rfm["total_profit"] = rfm["total_profit"].round(2)
    rfm["avg_order_value"] = rfm["avg_order_value"].round(2)

    # Lower recency_days = more recent = higher quartile score (4 = most recent)
    rfm["recency_days_quartile"] = pd.qcut(
        rfm["recency_days"].rank(method="first"), 4, labels=[4, 3, 2, 1]
    ).astype(int)
    rfm["frequency_quartile"] = pd.qcut(
        rfm["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]
    ).astype(int)
    rfm["monetary_quartile"] = pd.qcut(
        rfm["monetary"].rank(method="first"), 4, labels=[1, 2, 3, 4]
    ).astype(int)

    rfm["rfm_score"] = (
        rfm["recency_days_quartile"].astype(str)
        + rfm["frequency_quartile"].astype(str)
        + rfm["monetary_quartile"].astype(str)
    )

    def assign_segment(row: pd.Series) -> str:
        r, f, m = row["recency_days_quartile"], row["frequency_quartile"], row["monetary_quartile"]
        if r >= 3 and f >= 3 and m >= 3:
            return "Champions"
        if r >= 3 and f >= 3:
            return "Loyal"
        if r >= 3 and f <= 2:
            return "Potential Loyalist"
        if r <= 2 and f >= 3:
            return "Needs Attention"
        return "At Risk"

    rfm["segment"] = rfm.apply(assign_segment, axis=1)
    rfm = rfm.merge(customers, on="customer_id", how="left")
    return rfm.sort_values("monetary", ascending=False)


def generate_charts(
    monthly: pd.DataFrame,
    category: pd.DataFrame,
    region: pd.DataFrame,
    rfm: pd.DataFrame,
) -> None:
    """Generate clean, portfolio-ready PNG visualizations."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})

    # 1. Monthly Revenue & Profit Trend
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(monthly["order_month"], monthly["revenue"], marker="o", linewidth=2.2, color=PALETTE["navy"], label="Revenue ($)")
    ax.plot(monthly["order_month"], monthly["profit"], marker="s", linewidth=2.0, color=PALETTE["teal"], label="Profit ($)")
    ax.fill_between(monthly["order_month"], monthly["revenue"], color=PALETTE["blue"], alpha=0.08)
    ax.set_title("Monthly Revenue & Profit Trend (2024–2025)", fontsize=13, fontweight="bold", color="#0F172A", pad=12)
    ax.set_ylabel("USD ($)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=45, ha="right", fontsize=8.5)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "monthly_revenue.png", dpi=180)
    plt.close()

    # 2. Category Revenue & Profit
    cat_sorted = category.sort_values("revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    y = np.arange(len(cat_sorted))
    ax.barh(y + 0.18, cat_sorted["revenue"], height=0.35, color=PALETTE["navy"], label="Revenue ($)")
    ax.barh(y - 0.18, cat_sorted["profit"], height=0.35, color=PALETTE["teal"], label="Profit ($)")
    ax.set_yticks(y)
    ax.set_yticklabels(cat_sorted["category"], fontsize=10)
    ax.set_title("Revenue & Profit by Product Category", fontsize=13, fontweight="bold", color="#0F172A", pad=12)
    ax.set_xlabel("USD ($)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "category_revenue.png", dpi=180)
    plt.close()

    # 3. Customer RFM Segments
    seg_counts = rfm["segment"].value_counts()
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.bar(seg_counts.index, seg_counts.values, color=[PALETTE["navy"], PALETTE["blue"], PALETTE["teal"], "#F59E0B", PALETTE["red"]][: len(seg_counts)], width=0.55)
    ax.bar_label(bars, padding=3, fontsize=9.5, fontweight="bold")
    ax.set_title("Customer Segmentation Distribution (RFM Analysis)", fontsize=13, fontweight="bold", color="#0F172A", pad=12)
    ax.set_ylabel("Customer Count")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "customer_segments.png", dpi=180)
    plt.close()

    # 4. Regional Performance
    reg_sorted = region.sort_values("revenue", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.bar(reg_sorted["region"], reg_sorted["revenue"], color=PALETTE["blue"], width=0.5)
    ax.bar_label(bars, fmt="$%.0f", padding=3, fontsize=9)
    ax.set_title("Delivered Revenue by Sales Region", fontsize=13, fontweight="bold", color="#0F172A", pad=12)
    ax.set_ylabel("Revenue ($)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "regional_performance.png", dpi=180)
    plt.close()


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df, customers, audit = load_and_validate_data()

    # Export full cleaned orders dataset
    df.to_csv(PROCESSED_DIR / "cleaned_orders.csv", index=False)

    delivered = df[df["order_status"] == "Delivered"].copy()
    snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)

    # 1. Monthly KPIs
    monthly = (
        delivered.groupby("order_month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            units=("quantity", "sum"),
        )
        .sort_values("order_month")
    )
    monthly["profit_margin_pct"] = (monthly["profit"] / monthly["revenue"] * 100).round(2)
    monthly["aov"] = (monthly["revenue"] / monthly["orders"]).round(2)
    monthly["mom_growth_pct"] = (monthly["revenue"].pct_change() * 100).round(2)
    monthly.to_csv(PROCESSED_DIR / "monthly_kpis.csv", index=False)

    # 2. Category Performance
    category = (
        delivered.groupby("category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
        )
        .sort_values("revenue", ascending=False)
    )
    category["profit_margin_pct"] = (category["profit"] / category["revenue"] * 100).round(2)
    category["revenue_share_pct"] = (category["revenue"] / category["revenue"].sum() * 100).round(2)
    category.to_csv(PROCESSED_DIR / "category_performance.csv", index=False)

    # 3. Product Performance
    product = (
        delivered.groupby(["product", "category"], as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
            avg_discount_pct=("discount_pct", lambda x: round(x.mean() * 100, 2)),
        )
        .sort_values("revenue", ascending=False)
    )
    product["profit_margin_pct"] = (product["profit"] / product["revenue"] * 100).round(2)
    product.to_csv(PROCESSED_DIR / "product_performance.csv", index=False)

    # 4. Regional Performance
    region = (
        delivered.groupby("region", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
    )
    region["profit_margin_pct"] = (region["profit"] / region["revenue"] * 100).round(2)
    region.to_csv(PROCESSED_DIR / "regional_performance.csv", index=False)

    # 5. Customer RFM
    rfm = compute_rfm(delivered, customers, snapshot_date)
    rfm.to_csv(PROCESSED_DIR / "customer_rfm.csv", index=False)

    # 6. Executive KPIs
    rev = delivered["revenue"].sum()
    profit = delivered["profit"].sum()
    deliv_orders = delivered["order_id"].nunique()
    exec_kpis = pd.DataFrame(
        [
            {
                "total_orders": int(df["order_id"].nunique()),
                "delivered_orders": int(deliv_orders),
                "customers": int(delivered["customer_id"].nunique()),
                "repeat_customers": int((rfm["frequency"] > 1).sum()),
                "repeat_rate_pct": round((rfm["frequency"] > 1).mean() * 100, 2),
                "revenue": round(rev, 2),
                "profit": round(profit, 2),
                "profit_margin_pct": round(profit / rev * 100, 2) if rev else 0.0,
                "average_order_value": round(rev / deliv_orders, 2) if deliv_orders else 0.0,
                "cancellation_rate_pct": round((df["order_status"] == "Cancelled").mean() * 100, 2),
                "return_rate_pct": round((df["order_status"] == "Returned").mean() * 100, 2),
            }
        ]
    )
    exec_kpis.to_csv(PROCESSED_DIR / "executive_kpis.csv", index=False)

    generate_charts(monthly, category, region, rfm)
    logger.info("Pipeline finished successfully. Executive KPIs:\n%s", exec_kpis.to_string(index=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logger.exception("Pipeline failed: %s", exc)
        sys.exit(1)
