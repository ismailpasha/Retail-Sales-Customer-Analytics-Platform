"""Makes the five dashboard images in the images folder."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from .config import AMBER, BG, CORAL, CURRENCY, GRID, IMAGES, NAVY, SLATE, TEAL
from .metrics import category_table, cohort_retention, forecast, kpis, monthly, repeat_customers, rfm, seller_table

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID,
                     "axes.labelcolor": SLATE, "xtick.color": SLATE,
                     "ytick.color": SLATE, "text.color": NAVY})


def money(v):
    if abs(v) >= 1e6:
        return f"{CURRENCY}{v/1e6:.2f}M"
    if abs(v) >= 1e3:
        return f"{CURRENCY}{v/1e3:.0f}K"
    return f"{CURRENCY}{v:,.0f}"


def page(title, subtitle):
    fig = plt.figure(figsize=(16, 9), dpi=200)
    fig.patch.set_facecolor(BG)
    # green header band so this project does not look like my other dashboards
    fig.patches.append(plt.Rectangle((0, 0.885), 1, 0.115, transform=fig.transFigure,
                                     facecolor=NAVY, edgecolor="none", zorder=0))
    fig.patches.append(plt.Rectangle((0, 0.878), 1, 0.007, transform=fig.transFigure,
                                     facecolor=AMBER, edgecolor="none", zorder=0))
    fig.text(0.035, 0.968, title, fontsize=24, fontweight="bold", color="white", va="top")
    fig.text(0.035, 0.925, subtitle, fontsize=12, color="#CFE3D6", va="top")
    fig.text(0.965, 0.955, "OLIST BRAZIL", fontsize=11, fontweight="bold", color=AMBER, ha="right", va="top")
    fig.text(0.035, 0.025, "Source: Olist Brazilian e-commerce dataset (2016-2018)  -  Revenue = delivered orders only, item price without freight  -  Currency: BRL",
             fontsize=9.5, color=SLATE)
    return fig


def card(fig, x, y, w, h):
    fig.patches.append(plt.Rectangle((x, y), w, h, transform=fig.transFigure,
                                     facecolor="white", edgecolor=GRID, zorder=0))
    fig.patches.append(plt.Rectangle((x, y + h - 0.008), w, 0.008, transform=fig.transFigure,
                                     facecolor=TEAL, edgecolor="none", zorder=1))


def kpi_card(fig, x, label, value, note, spark, good=True):
    card(fig, x, 0.728, 0.145, 0.125)
    fig.text(x + 0.012, 0.828, label.upper(), fontsize=9.5, color=SLATE, fontweight="bold")
    fig.text(x + 0.012, 0.798, value, fontsize=20, fontweight="bold", color=NAVY)
    fig.text(x + 0.012, 0.761, note, fontsize=9.5, color=TEAL if good else CORAL, fontweight="bold")
    ax = fig.add_axes([x + 0.082, 0.735, 0.055, 0.045], zorder=5)
    ax.axis("off"); ax.set_facecolor("none")
    ax.plot(spark, color=TEAL if good else CORAL, lw=1.8)
    ax.fill_between(range(len(spark)), spark, alpha=0.15, color=TEAL)


def style(ax, title=None):
    ax.set_facecolor("white")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.7); ax.set_axisbelow(True)
    ax.tick_params(labelsize=10)
    if title:
        ax.set_title(title, fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=12)


def save(fig, name):
    IMAGES.mkdir(parents=True, exist_ok=True)
    path = IMAGES / name
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def page_overview(df, items, mon, k):
    fig = page("Executive Overview", "Delivered orders only. Last complete month is Aug 2018 in this dataset")
    complete = mon[~mon["is_partial"]]
    last, prev = complete.iloc[-1], complete.iloc[-2]
    def delta(col):
        return (last[col] / prev[col] - 1) * 100
    cards = [
        ("Revenue", money(k["revenue"]), f"{delta('revenue'):+.1f}% Aug vs Jul", complete["revenue"], True),
        ("Delivered orders", f"{k['orders']:,}", f"{delta('orders'):+.1f}% Aug vs Jul", complete["orders"], True),
        ("Customers", f"{k['customers']:,}", "unique customer ids", complete["customers"], True),
        ("Avg order value", f"{CURRENCY}{k['aov']:,.0f}", "item price, no freight", complete["aov"], True),
        ("Avg review", f"{k['avg_review']:.2f} / 5", f"{k['avg_delivery_days']:.1f} days avg delivery", complete["avg_review"], True),
        ("Late deliveries", f"{k['late_pct']:.1f}%", f"{k['cancelled_pct']:.1f}% orders cancelled", complete["late_pct"], False),
    ]
    for i, (label, value, note, spark, good) in enumerate(cards):
        kpi_card(fig, 0.035 + i * 0.157, label, value, note, spark.values, good)

    ax = fig.add_axes([0.055, 0.40, 0.56, 0.28]); style(ax, "Monthly revenue trend (area, complete months)")
    complete_mon = mon[~mon["is_partial"]]
    ax.fill_between(complete_mon["month"], complete_mon["revenue"] / 1e6, color=TEAL, alpha=0.25)
    ax.plot(complete_mon["month"], complete_mon["revenue"] / 1e6, color=TEAL, lw=2.6, marker="o", ms=4)
    ax.plot(complete_mon["month"], complete_mon["rolling_3m"] / 1e6, color=NAVY, lw=2, ls="--", label="3 month rolling avg")
    peak = complete_mon.loc[complete_mon["revenue"].idxmax()]
    ax.annotate(f"Peak {peak['month'].strftime('%b %y')}\n{money(peak['revenue'])}",
                (peak["month"], peak["revenue"] / 1e6), textcoords="offset points",
                xytext=(-30, 14), fontsize=10, fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="->", color=NAVY))
    ax.set_ylabel(f"{CURRENCY} millions"); ax.legend(frameon=False, fontsize=10)
    ax.tick_params(axis="x", rotation=30, labelsize=9)

    cat_all = category_table(items)
    cat = cat_all.head(6).copy()
    other = pd.DataFrame([{"category": "other categories",
                           "revenue": cat_all.iloc[6:]["revenue"].sum(),
                           "share_pct": cat_all.iloc[6:]["share_pct"].sum()}])
    cat = pd.concat([cat[["category", "revenue", "share_pct"]], other], ignore_index=True)
    ax = fig.add_axes([0.63, 0.385, 0.27, 0.31]); ax.set_facecolor("white")
    ax.set_title("Revenue share by category", fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=12)
    colours = [NAVY, TEAL, AMBER, "#7FB069", "#4C956C", "#95B8A2", "#C9D6C5"]
    wedges, _ = ax.pie(cat["revenue"], colors=colours, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
    ax.text(0, 0, "R$13.22M\ntotal", ha="center", va="center", fontsize=12, fontweight="bold", color=NAVY)
    ax.legend(wedges, [f"{c} {s:.0f}%" for c, s in zip(cat["category"], cat["share_pct"])],
              loc="center left", bbox_to_anchor=(0.92, 0.5), frameon=False, fontsize=9)

    states = (df[df["is_delivered"]].groupby("customer_state")["item_revenue"].sum()
              .nlargest(8))
    share = states / k["revenue"] * 100
    ax = fig.add_axes([0.055, 0.10, 0.56, 0.22]); ax.axis("off"); ax.set_facecolor("white")
    ax.set_title("Revenue by state, block size = share of revenue", fontsize=13,
                 fontweight="bold", color=NAVY, loc="left", pad=12)
    # simple treemap-style blocks, two rows
    blocks = list(zip(states.index, share.values))
    row1, row2 = blocks[:3], blocks[3:]
    for row, y, h in [(row1, 0.45, 0.55), (row2, 0.0, 0.42)]:
        total = sum(v for _, v in row); x = 0
        for j, (state, pct) in enumerate(row):
            w = pct / total
            ax.add_patch(plt.Rectangle((x, y), w - 0.008, h, facecolor=[NAVY, TEAL, "#7FB069", AMBER, "#4C956C"][j % 5],
                                       edgecolor="white", linewidth=2))
            if w > 0.09:
                ax.text(x + w / 2, y + h / 2, f"{state}\n{pct:.0f}%", ha="center", va="center",
                        color="white", fontsize=11, fontweight="bold")
            x += w
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)

    fig.text(0.70, 0.315, "Notes", fontsize=13, fontweight="bold", color=NAVY)
    sp_share = share.iloc[0]
    notes = [f"- Sao Paulo (SP) is {sp_share:.0f}% of revenue.",
             "- Nov 2017 is the biggest month, Black Friday period.",
             f"- Freight adds {money(k['freight'])} on top of item revenue.",
             "- Reviews and delivery are on page 2."]
    fig.text(0.70, 0.29, "\n\n".join(notes), fontsize=11, color=SLATE, va="top")
    return save(fig, "01-executive-overview.png")


def page_delivery(df, k):
    fig = page("Delivery and Reviews", "How long delivery takes, how often it is late, and what that does to review scores")
    delivered = df[df["is_delivered"]].copy()
    ax = fig.add_axes([0.055, 0.48, 0.42, 0.36]); style(ax, "Delivery days spread by state (box plot, top 6 states)")
    top_states = delivered["customer_state"].value_counts().head(6).index.tolist()
    box_data = [delivered.loc[delivered["customer_state"] == st, "delivery_days"].dropna().clip(upper=40)
                for st in top_states]
    bp = ax.boxplot(box_data, tick_labels=top_states, patch_artist=True, showfliers=False,
                    medianprops=dict(color=CORAL, linewidth=2))
    for patch in bp["boxes"]:
        patch.set_facecolor("#DCEFE3"); patch.set_edgecolor(TEAL)
    ax.set_ylabel("Days from order to delivery"); ax.set_xlabel("Customer state")

    delivered["delivery_bucket"] = pd.cut(
        delivered["delivery_days"], [0, 5, 10, 15, 20, 30, 200],
        labels=["0-5", "6-10", "11-15", "16-20", "21-30", "30+"])
    by_bucket = delivered.groupby("delivery_bucket", observed=True).agg(
        review=("review_score", "mean"), orders=("order_id", "count"))
    ax = fig.add_axes([0.55, 0.48, 0.415, 0.36]); style(ax, "Slower delivery, lower review score")
    ax.fill_between(range(len(by_bucket)), by_bucket["orders"] / by_bucket["orders"].max() * 5,
                    color=AMBER, alpha=0.25, label="Order volume (scaled)")
    ax.plot(range(len(by_bucket)), by_bucket["review"], color=CORAL, lw=3, marker="o", ms=8)
    for i, v in enumerate(by_bucket["review"]):
        ax.text(i, v + 0.18, f"{v:.2f}", ha="center", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xticks(range(len(by_bucket)), by_bucket.index)
    ax.set_ylim(0, 5.4); ax.set_xlabel("Delivery days"); ax.set_ylabel("Average review score")
    ax.legend(frameon=False, fontsize=9, loc="lower left")

    late_state = (delivered.groupby("customer_state")
                  .agg(late=("is_late", "mean"), orders=("order_id", "count"),
                       days=("delivery_days", "mean"))
                  .query("orders >= 500").sort_values("late", ascending=False).head(10).iloc[::-1])
    ax = fig.add_axes([0.075, 0.10, 0.40, 0.28]); style(ax, "Late delivery % by state (min 500 orders)")
    vals = late_state["late"] * 100
    ax.hlines(late_state.index, 0, vals, color=CORAL, lw=2.5)
    ax.plot(vals, late_state.index, "o", color=CORAL, ms=9)
    ax.axvline(k["late_pct"], color=NAVY, ls="--", lw=1.8, label=f"Overall {k['late_pct']:.1f}%")
    for i, v in enumerate(vals):
        ax.text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=9.5)
    ax.set_xlim(0, vals.max() * 1.28); ax.set_xlabel("% late"); ax.legend(frameon=False, fontsize=9)

    status = df["order_status"].value_counts()
    funnel = pd.Series({"All orders": len(df),
                        "Approved / invoiced": int((df["order_status"] != "created").sum()),
                        "Shipped or delivered": int(df["order_status"].isin(["shipped", "delivered"]).sum()),
                        "Delivered": int((df["order_status"] == "delivered").sum())})
    ax = fig.add_axes([0.55, 0.10, 0.415, 0.28]); ax.axis("off"); ax.set_facecolor("white")
    ax.set_title("Order funnel, where orders drop off", fontsize=13, fontweight="bold",
                 color=NAVY, loc="left", pad=12)
    maxv = funnel.max()
    for i, (label, v) in enumerate(funnel.items()):
        w = v / maxv; y = 0.78 - i * 0.22
        ax.add_patch(plt.Rectangle(((1 - w) / 2, y - 0.09), w, 0.17,
                                   facecolor=[SLATE, TEAL, "#4C956C", NAVY][i], edgecolor="white"))
        ax.text(0.5, y, f"{label}: {v:,} ({v / len(df) * 100:.1f}%)", ha="center", va="center",
                color="white", fontsize=10.5, fontweight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    return save(fig, "02-delivery-and-reviews.png")


def page_customer(df):
    fig = page("Customers", "Repeat buying is low in this dataset, so I checked it properly with customer_unique_id")
    customers = repeat_customers(df)
    repeat_rate = (customers["orders"] > 1).mean() * 100
    table = rfm(df)
    seg = table.groupby("segment").agg(customers=("customer_unique_id", "count"),
                                       revenue=("spent", "sum"))
    order = ["Repeat, recent", "Repeat, older", "New, high spend", "One-time", "One-time, long ago"]
    seg = seg.reindex([s for s in order if s in seg.index])
    ax = fig.add_axes([0.135, 0.48, 0.34, 0.36]); style(ax, "Segments: share of customers vs share of revenue")
    cust_share = seg["customers"] / seg["customers"].sum() * 100
    rev_share = seg["revenue"] / seg["revenue"].sum() * 100
    y = range(len(seg))
    ax.barh([i + 0.2 for i in y], cust_share.values, height=0.36, color=SLATE, label="% of customers")
    ax.barh([i - 0.2 for i in y], rev_share.values, height=0.36, color=TEAL, label="% of revenue")
    ax.set_yticks(list(y), seg.index, fontsize=9.5)
    ax.invert_yaxis(); ax.set_xlabel("% share"); ax.legend(frameon=False, fontsize=9, loc="lower right")
    for i, (c, r) in enumerate(zip(cust_share.values, rev_share.values)):
        ax.text(c + 0.7, i + 0.2, f"{c:.0f}%", va="center", fontsize=9)
        ax.text(r + 0.7, i - 0.2, f"{r:.0f}%", va="center", fontsize=9, fontweight="bold")

    cohort = cohort_retention(df)
    ax = fig.add_axes([0.55, 0.48, 0.415, 0.36]); style(ax, "Cohort retention curves, % ordering again")
    for cohort_name, row in cohort.iloc[-8:].iterrows():
        vals = row.dropna()
        ax.plot(vals.index[1:], vals.values[1:], marker="o", ms=4, lw=1.8, label=str(cohort_name))
    ax.set_xlabel("Months after first order"); ax.set_ylabel("% retained")
    ax.set_ylim(0, 1.0); ax.legend(frameon=False, fontsize=8.5, ncol=2, title="First order month")

    spend = customers["spent"].clip(upper=600)
    ax = fig.add_axes([0.055, 0.10, 0.42, 0.28]); style(ax, "How much each customer spent in total (distribution)")
    counts, edges = np.histogram(spend, bins=35)
    centres = (edges[:-1] + edges[1:]) / 2
    ax.fill_between(centres, counts, color=TEAL, alpha=0.3)
    ax.plot(centres, counts, color=TEAL, lw=2.4)
    ax.axvline(customers["spent"].median(), color=CORAL, lw=2, ls="--",
               label=f"Median {CURRENCY}{customers['spent'].median():.0f}")
    ax.set_xlabel(f"Total spent per customer ({CURRENCY}, capped at 600)")
    ax.set_ylabel("Customers"); ax.legend(frameon=False, fontsize=10)

    fig.text(0.55, 0.375, "What I noticed", fontsize=13, fontweight="bold", color=NAVY)
    lines = [f"- Only {repeat_rate:.1f}% of customers ordered more than once.",
             "- Cohort numbers after month 0 are under 1% most months.",
             "- So growth here comes from new customers, not repeat sales.",
             "- That is very different from my e-commerce project where",
             "  repeat rate was 65.6%."]
    fig.text(0.55, 0.345, "\n".join(lines), fontsize=11, color=SLATE, va="top")
    return save(fig, "03-customers.png")


def page_seller(items, tables):
    fig = page("Sellers and Categories", "Seller ids are hashed in the data, so I ranked sellers by revenue and review score instead of showing ids")
    cat = category_table(items)
    top = cat.head(20)
    ax = fig.add_axes([0.055, 0.48, 0.50, 0.36]); style(ax, "Categories: price vs freight cost (bubble = revenue)")
    ax.scatter(top["avg_price"], top["freight_pct_of_price"],
               s=top["revenue"] / 4000, c=top["share_pct"], cmap="YlGn",
               alpha=0.75, edgecolors=NAVY, linewidths=0.5)
    for _, r in top.head(6).iterrows():
        ax.annotate(r["category"], (r["avg_price"], r["freight_pct_of_price"]),
                    fontsize=8.5, xytext=(4, 4), textcoords="offset points")
    ax.set_xlabel(f"Average item price ({CURRENCY})")
    ax.set_ylabel("Freight as % of price")

    sellers = seller_table(items, tables["sellers"])
    big = sellers[sellers["orders"] >= 100]
    ax = fig.add_axes([0.63, 0.48, 0.335, 0.36]); style(ax, "Sellers with 100+ orders: revenue vs review")
    ax.scatter(big["revenue"] / 1e3, big["avg_review"], s=np.clip(big["orders"] / 4, 12, 180),
               c=big["late_pct"], cmap="RdYlGn_r", alpha=0.7, edgecolors="white", lw=0.4)
    ax.set_xlabel(f"Seller revenue ({CURRENCY} thousands)"); ax.set_ylabel("Average review")
    ax.set_ylim(2.5, 5)

    ax = fig.add_axes([0.055, 0.10, 0.91, 0.28]); ax.axis("off"); ax.set_facecolor("white")
    ax.set_title("Top 8 categories", fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=14)
    top8 = cat.head(8)
    cell_text = [[r.category, money(r.revenue), f"{r.share_pct:.1f}%", f"{int(r.items):,}",
                  f"{CURRENCY}{r.avg_price:,.0f}", f"{r.freight_pct_of_price:.0f}%"]
                 for r in top8.itertuples()]
    tbl = ax.table(cellText=cell_text,
                   colLabels=["Category", "Revenue", "Share", "Items", "Avg price", "Freight as % of price"],
                   colWidths=[0.30, 0.14, 0.10, 0.14, 0.14, 0.18], loc="center")
    tbl.auto_set_font_size(False); tbl.set_fontsize(11); tbl.scale(1, 1.6)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(GRID)
        if r == 0:
            cell.set_facecolor(NAVY); cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor(BG)
    return save(fig, "04-sellers-and-categories.png")


def page_payments(df, tables, mon):
    fig = page("Payments and Forecast", "How customers pay, and a simple revenue forecast from complete months")
    payments = tables["payments"].merge(df[["order_id", "is_delivered"]], on="order_id", how="left")
    payments = payments[payments["is_delivered"]]
    pay = payments.groupby("payment_type")["payment_value"].sum().sort_values(ascending=False)
    share = pay / pay.sum() * 100
    ax = fig.add_axes([0.035, 0.465, 0.46, 0.39]); ax.set_facecolor("white")
    ax.set_title("Payment mix by value (delivered orders)", fontsize=13, fontweight="bold",
                 color=NAVY, loc="left", pad=12)
    wedges, _ = ax.pie(pay.values, colors=[NAVY, TEAL, AMBER, SLATE][:len(pay)],
                       startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2))
    ax.text(0, 0, money(pay.sum()) + "\npaid", ha="center", va="center",
            fontsize=12, fontweight="bold", color=NAVY)
    ax.legend(wedges, [f"{t} {money(v)} ({s:.0f}%)" for t, v, s in zip(pay.index, pay.values, share.values)],
              loc="center left", bbox_to_anchor=(0.95, 0.5), frameon=False, fontsize=9.5)

    inst = payments[payments["payment_type"] == "credit_card"]["payment_installments"].clip(upper=12)
    ax = fig.add_axes([0.55, 0.48, 0.415, 0.36]); style(ax, "Credit card installments")
    counts = inst.value_counts().sort_index()
    ax.fill_between(counts.index, counts.values, color=TEAL, alpha=0.3, step="mid")
    ax.plot(counts.index, counts.values, color=TEAL, lw=2.6, marker="o", ms=5)
    ax.set_xlabel("Number of installments"); ax.set_ylabel("Payments")

    fc = forecast(mon, periods=3)
    complete = mon[~mon["is_partial"]]
    ax = fig.add_axes([0.055, 0.10, 0.56, 0.28]); style(ax, "Monthly revenue and 3 month forecast (80% interval)")
    ax.plot(complete["month"], complete["revenue"] / 1e6, color=NAVY, lw=2.4, marker="o", ms=4, label="Actual")
    ax.plot(fc["month"], fc["forecast"] / 1e6, color=CORAL, lw=2.4, ls="--", marker="s", label="Forecast")
    ax.fill_between(fc["month"], fc["lower"] / 1e6, fc["upper"] / 1e6, color=CORAL, alpha=0.18)
    for _, row in fc.iterrows():
        ax.annotate(money(row["forecast"]), (row["month"], row["forecast"] / 1e6),
                    textcoords="offset points", xytext=(0, 10), ha="center",
                    fontsize=10, fontweight="bold")
    ax.set_ylabel(f"{CURRENCY} millions"); ax.legend(frameon=False, fontsize=10)
    ax.tick_params(axis="x", rotation=30)

    fig.text(0.68, 0.375, "Notes", fontsize=13, fontweight="bold", color=NAVY)
    cc_share = share.get("credit_card", 0)
    fig.text(0.68, 0.345,
             f"- Credit card is {cc_share:.0f}% of payment value.\n\n"
             "- Many customers pay in installments, which is\n  common in Brazil.\n\n"
             "- Forecast is a simple baseline from median\n  monthly growth, not a complex model.",
             fontsize=11, color=SLATE, va="top")
    return save(fig, "05-payments-and-forecast.png")


def build_all(df, items, tables):
    mon, k = monthly(df), kpis(df)
    return [page_overview(df, items, mon, k), page_delivery(df, k), page_customer(df),
            page_seller(items, tables), page_payments(df, tables, mon)]
