"""Loading the Olist tables and joining them together.

Notes:
- I only count delivered orders as revenue. Cancelled and unavailable
  orders are kept for the status chart but not in sales numbers.
- customer_id is per order in this dataset. customer_unique_id is the
  actual person, so repeat buying is checked with that column.
"""
import pandas as pd

from .config import RAW


def load_tables():
    orders = pd.read_csv(
        RAW / "olist_orders_dataset.csv",
        parse_dates=[
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )
    tables = {
        "orders": orders,
        "items": pd.read_csv(RAW / "olist_order_items_dataset.csv"),
        "payments": pd.read_csv(RAW / "olist_order_payments_dataset.csv"),
        "reviews": pd.read_csv(RAW / "olist_order_reviews_dataset.csv"),
        "customers": pd.read_csv(RAW / "olist_customers_dataset.csv"),
        "products": pd.read_csv(RAW / "olist_products_dataset.csv"),
        "sellers": pd.read_csv(RAW / "olist_sellers_dataset.csv"),
        "translation": pd.read_csv(RAW / "product_category_name_translation.csv"),
    }
    return tables


def build_order_table(tables):
    """One row per order with revenue, delivery and review info."""
    orders = tables["orders"].copy()
    item_totals = (
        tables["items"]
        .groupby("order_id")
        .agg(item_revenue=("price", "sum"), freight=("freight_value", "sum"),
             items=("order_item_id", "count"), sellers=("seller_id", "nunique"))
        .reset_index()
    )
    payment_totals = (
        tables["payments"]
        .groupby("order_id")
        .agg(payment_value=("payment_value", "sum"),
             installments=("payment_installments", "max"))
        .reset_index()
    )
    review_scores = (
        tables["reviews"].groupby("order_id")["review_score"].mean().rename("review_score")
    )
    df = (
        orders.merge(item_totals, on="order_id", how="left")
        .merge(payment_totals, on="order_id", how="left")
        .merge(review_scores, on="order_id", how="left")
        .merge(
            tables["customers"][["customer_id", "customer_unique_id", "customer_state", "customer_city"]],
            on="customer_id", how="left",
        )
    )
    df["month"] = df["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    df["delivery_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    df["is_late"] = df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]
    df["is_delivered"] = df["order_status"] == "delivered"
    return df


def build_item_table(tables, order_table):
    """One row per item with English category name and customer state."""
    products = tables["products"].merge(tables["translation"], on="product_category_name", how="left")
    products["category"] = (
        products["product_category_name_english"]
        .fillna(products["product_category_name"])
        .str.replace("_", " ")
    )
    items = tables["items"].merge(
        products[["product_id", "category"]], on="product_id", how="left"
    ).merge(
        order_table[["order_id", "month", "is_delivered", "customer_state", "review_score", "is_late"]],
        on="order_id", how="left",
    )
    return items
