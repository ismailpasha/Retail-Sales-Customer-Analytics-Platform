"""Builds the dashboard images and the cleaned summary tables.

Run: python scripts/build_dashboard.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import CLEANED
from src.dashboard import build_all
from src.data import build_item_table, build_order_table, load_tables
from src.metrics import category_table, cohort_retention, forecast, kpis, monthly, rfm, seller_table


def main():
    tables = load_tables()
    df = build_order_table(tables)
    items = build_item_table(tables, df)
    print("KPIs:", {k: round(v, 3) if isinstance(v, float) else v for k, v in kpis(df).items()})
    CLEANED.mkdir(parents=True, exist_ok=True)
    monthly(df).to_csv(CLEANED / "monthly_kpis.csv", index=False)
    segments = rfm(df)
    segments.groupby("segment").agg(customers=("customer_unique_id", "count"),
                                    revenue=("spent", "sum")).to_csv(CLEANED / "customer_segment_summary.csv")
    segments[segments["orders"] > 1].to_csv(CLEANED / "repeat_customers.csv", index=False)
    cohort_retention(df).to_csv(CLEANED / "cohort_retention.csv")
    category_table(items).to_csv(CLEANED / "category_summary.csv", index=False)
    seller_table(items, tables["sellers"]).head(500).to_csv(CLEANED / "seller_summary_top500.csv", index=False)
    forecast(monthly(df)).to_csv(CLEANED / "forecast.csv", index=False)
    for path in build_all(df, items, tables):
        print("Wrote", path)


if __name__ == "__main__":
    main()
