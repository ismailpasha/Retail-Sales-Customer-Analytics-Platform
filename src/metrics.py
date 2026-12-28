"""KPI, monthly, RFM, cohort, category and forecast calculations."""
import numpy as np
import pandas as pd


def kpis(df):
    delivered = df[df["is_delivered"]]
    return {
        "revenue": float(delivered["item_revenue"].sum()),
        "freight": float(delivered["freight"].sum()),
        "orders": int(len(delivered)),
        "all_orders": int(len(df)),
        "customers": int(df["customer_unique_id"].nunique()),
        "items": int(delivered["items"].sum()),
        "aov": float(delivered["item_revenue"].mean()),
        "avg_review": float(delivered["review_score"].mean()),
        "avg_delivery_days": float(delivered["delivery_days"].mean()),
        "median_delivery_days": float(delivered["delivery_days"].median()),
        "late_pct": float(delivered["is_late"].mean() * 100),
        "cancelled_pct": float((df["order_status"] == "canceled").mean() * 100),
    }


def monthly(df):
    delivered = df[df["is_delivered"]]
    out = (
        delivered.groupby("month")
        .agg(revenue=("item_revenue", "sum"), orders=("order_id", "count"),
             customers=("customer_unique_id", "nunique"),
             avg_review=("review_score", "mean"), late_pct=("is_late", "mean"))
        .reset_index()
    )
    out["late_pct"] = out["late_pct"] * 100
    out["aov"] = out["revenue"] / out["orders"]
    out["mom_pct"] = out["revenue"].pct_change() * 100
    out["rolling_3m"] = out["revenue"].rolling(3).mean()
    # Sep-Dec 2016 and Sep-Oct 2018 have very few orders in the source
    # data, so I mark months with under 1000 orders as partial.
    out["is_partial"] = out["orders"] < 1000
    out.loc[out["is_partial"].shift(1, fill_value=False), "mom_pct"] = np.nan
    return out


def repeat_customers(df):
    delivered = df[df["is_delivered"]]
    per_customer = delivered.groupby("customer_unique_id").agg(
        orders=("order_id", "count"), spent=("item_revenue", "sum"),
        last_order=("order_purchase_timestamp", "max"),
        first_order=("order_purchase_timestamp", "min"),
        state=("customer_state", "first"),
    ).reset_index()
    return per_customer


def rfm(df):
    customers = repeat_customers(df)
    snapshot = customers["last_order"].max() + pd.Timedelta(days=1)
    customers["recency_days"] = (snapshot - customers["last_order"]).dt.days
    # Most customers ordered only once, so frequency scores are simple:
    # 1 order = low, 2 orders = mid, 3 or more = high.
    customers["f_score"] = np.select(
        [customers["orders"] >= 3, customers["orders"] == 2], [5, 3], default=1)
    customers["r_score"] = pd.qcut(
        customers["recency_days"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    customers["m_score"] = pd.qcut(
        customers["spent"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    def segment(row):
        if row.orders >= 2 and row.r_score >= 4:
            return "Repeat, recent"
        if row.orders >= 2:
            return "Repeat, older"
        if row.r_score >= 4 and row.m_score >= 4:
            return "New, high spend"
        if row.r_score <= 2:
            return "One-time, long ago"
        return "One-time"

    customers["segment"] = customers.apply(segment, axis=1)
    return customers.sort_values("spent", ascending=False)


def cohort_retention(df, max_periods=10):
    delivered = df[df["is_delivered"]].copy()
    delivered["order_month"] = delivered["order_purchase_timestamp"].dt.to_period("M")
    first = delivered.groupby("customer_unique_id")["order_month"].min().rename("cohort")
    delivered = delivered.join(first, on="customer_unique_id")
    delivered["period"] = (
        (delivered["order_month"].dt.year - delivered["cohort"].dt.year) * 12
        + (delivered["order_month"].dt.month - delivered["cohort"].dt.month)
    )
    counts = delivered.groupby(["cohort", "period"])["customer_unique_id"].nunique().unstack(fill_value=0)
    retention = counts.div(counts[0], axis=0) * 100
    # blank out months that had not happened yet for that cohort
    for cohort in retention.index:
        observed = (delivered["order_month"].max() - cohort).n
        retention.loc[cohort, retention.columns > observed] = np.nan
    # keep cohorts with at least 1000 customers so the table is readable
    big = counts[0] >= 1000
    return retention[big].iloc[:, : max_periods + 1]


def category_table(items):
    delivered = items[items["is_delivered"]]
    out = (
        delivered.groupby("category")
        .agg(revenue=("price", "sum"), items=("order_id", "count"),
             freight=("freight_value", "sum"), avg_price=("price", "mean"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    out["share_pct"] = out["revenue"] / out["revenue"].sum() * 100
    out["cumulative_pct"] = out["share_pct"].cumsum()
    out["freight_pct_of_price"] = out["freight"] / out["revenue"] * 100
    return out


def seller_table(items, sellers):
    delivered = items[items["is_delivered"]]
    out = (
        delivered.groupby("seller_id")
        .agg(revenue=("price", "sum"), items=("order_id", "count"),
             orders=("order_id", "nunique"), avg_review=("review_score", "mean"),
             late_pct=("is_late", "mean"))
        .reset_index()
    )
    out["late_pct"] = out["late_pct"] * 100
    out = out.merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left")
    return out.sort_values("revenue", ascending=False)


def forecast(monthly_df, periods=3):
    # simple baseline, same idea as my e-commerce project: median monthly
    # growth from complete months, capped, with a rough interval
    complete = monthly_df[~monthly_df["is_partial"]]
    growth = float(np.clip(complete["revenue"].pct_change().median(), -0.03, 0.06))
    last_month, value = complete.iloc[-1]["month"], complete.iloc[-1]["revenue"]
    spread = float(complete["revenue"].diff().std())
    rows = []
    for step in range(1, periods + 1):
        value = value * (1 + growth)
        margin = 1.28 * spread * np.sqrt(step)
        rows.append({"month": last_month + pd.offsets.MonthBegin(step),
                     "forecast": value, "lower": value - margin, "upper": value + margin})
    return pd.DataFrame(rows)
