"""Coffee Point Analytics: a Streamlit dashboard for a small coffee shop.

Pages: Overview, ABC analysis (products), FRM analysis (customers), Sales trends,
Inventory and Customer behaviour. Data comes from an Excel workbook with the sheets
Orders, Inventory and Customers; the bundled sample is used by default.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------
# Page setup and styling
# --------------------------------------------------------------------------

st.set_page_config(page_title="Coffee Point Analytics", page_icon="☕", layout="wide")

SAMPLE_DATA = Path(__file__).parent / "data" / "Coffee_Point_Data.xlsx"

ACCENT = "#FB923C"
PALETTE = ["#FB923C", "#FDBA74", "#FCD34D", "#F9A8A8", "#94C9A9", "#93B5E1", "#D6CFC7"]
ABC_COLORS = {"A": "#F97316", "B": "#FDBA74", "C": "#FEE2C5"}
SEGMENT_COLORS = {
    "VIPs": "#F97316",
    "Loyal Customers": "#FB923C",
    "Potential Loyalists": "#FCD34D",
    "Need Attention": "#FDBA74",
    "At Risk": "#F87171",
    "Lost Customers": "#D6CFC7",
}
SEGMENT_ORDER = list(SEGMENT_COLORS)

st.markdown(
    """
    <style>
      .block-container {padding-top: 2rem; padding-bottom: 3rem;}
      [data-testid="stMetricLabel"] p {font-size: 0.85rem; opacity: 0.75;}
      h1, h2, h3 {letter-spacing: -0.01em;}
      .page-caption {opacity: 0.7; margin-top: -0.6rem; margin-bottom: 1.2rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def style(fig, height=380, legend=True):
    """Apply one consistent look to every Plotly chart."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=50, b=20),
        font=dict(family="Inter, Segoe UI, sans-serif", size=13),
        title=dict(font=dict(size=16), x=0, xanchor="left"),
        legend=dict(orientation="h", yanchor="top", y=-0.15, x=0, xanchor="left", title=None)
        if legend else dict(visible=False),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.15)")
    return fig


def page_header(title, caption):
    st.title(title)
    st.markdown(f"<p class='page-caption'>{caption}</p>", unsafe_allow_html=True)


def money(x):
    return f"${x:,.0f}"


def csv_download(df, filename, label="Download CSV"):
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), file_name=filename,
                       mime="text/csv", icon=":material/download:")


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------

@st.cache_data(show_spinner="Loading data…")
def load_data(source):
    sheets = pd.read_excel(source, sheet_name=["Orders", "Inventory", "Customers"])
    orders = sheets["Orders"].copy()
    inventory = sheets["Inventory"].copy()
    customers = sheets["Customers"].copy()
    orders["Order_Date"] = pd.to_datetime(orders["Order_Date"])
    customers["Last_Purchase_Date"] = pd.to_datetime(customers["Last_Purchase_Date"])
    orders["Sales_Amount"] = orders["Quantity"] * orders["Price"]
    orders = orders.merge(inventory[["Product_ID", "Product_Name", "Category"]], on="Product_ID", how="left")
    return orders, inventory, customers


# --------------------------------------------------------------------------
# Analyses (same logic as the original project)
# --------------------------------------------------------------------------

def abc_table(orders):
    product_sales = orders.groupby("Product_Name")["Sales_Amount"].sum().sort_values(ascending=False)
    share = product_sales / product_sales.sum()
    cumulative = share.cumsum()
    category = pd.cut(cumulative, bins=[0, 0.7, 0.9, 1.0000001], labels=["A", "B", "C"])
    return pd.DataFrame({
        "Product": product_sales.index,
        "Sales": product_sales.values,
        "Share": share.values,
        "Cumulative": cumulative.values,
        "Class": category.astype(str).values,
    })


def classify_customer_segment(frm_score):
    recency, frequency, monetary = (int(c) for c in frm_score)
    if recency == 4 and frequency >= 3 and monetary >= 3:
        return "VIPs"
    if recency >= 3 and frequency >= 3:
        return "Loyal Customers"
    if recency >= 3 and frequency >= 2:
        return "Potential Loyalists"
    if recency == 2 and frequency >= 2:
        return "Need Attention"
    if recency == 1 and frequency >= 2:
        return "At Risk"
    return "Lost Customers"


def quartile_score(series, labels):
    """Quartile score; falls back to ranks when ties make quartile edges repeat."""
    try:
        return pd.qcut(series, q=4, labels=labels)
    except ValueError:
        return pd.qcut(series.rank(method="first"), q=4, labels=labels)


def frm_table(orders):
    last_day = orders["Order_Date"].max()
    frm = orders.groupby("Customer_ID").agg(
        Recency=("Order_Date", lambda x: (last_day - x.max()).days),
        Frequency=("Order_ID", "count"),
        Monetary=("Sales_Amount", "sum"),
    )
    frm["R"] = quartile_score(frm["Recency"], [4, 3, 2, 1])
    frm["F"] = quartile_score(frm["Frequency"], [1, 2, 3, 4])
    frm["M"] = quartile_score(frm["Monetary"], [1, 2, 3, 4])
    frm["FRM_Score"] = frm["R"].astype(str) + frm["F"].astype(str) + frm["M"].astype(str)
    frm["Segment"] = frm["FRM_Score"].apply(classify_customer_segment)
    return frm.reset_index()


# --------------------------------------------------------------------------
# Sidebar: data source, navigation, filters
# --------------------------------------------------------------------------

# page name -> (menu label, URL slug); ?page=<slug> opens a page directly
PAGES = {
    "Overview": ("🏠  Overview", "overview"),
    "ABC Analysis": ("🏷️  ABC Analysis", "abc"),
    "FRM Analysis": ("👥  FRM Analysis", "frm"),
    "Sales Trends": ("📈  Sales Trends", "trends"),
    "Inventory": ("📦  Inventory", "inventory"),
    "Customers": ("🧾  Customers", "customers"),
}
SLUG_TO_PAGE = {slug: name for name, (_, slug) in PAGES.items()}

with st.sidebar:
    st.markdown("## ☕ Coffee Point")
    st.caption("Sales, product and customer analytics")

    names = list(PAGES)
    start_page = SLUG_TO_PAGE.get(st.query_params.get("page", ""), "Overview")
    page = st.radio("Navigate", names, index=names.index(start_page),
                    format_func=lambda p: PAGES[p][0], label_visibility="collapsed")
    st.query_params["page"] = PAGES[page][1]

    st.divider()
    st.markdown("**Data**")
    uploaded = st.file_uploader("Upload your own Excel file", type=["xlsx"],
                                help="Needs the sheets Orders, Inventory and Customers.")

source = uploaded if uploaded is not None else (SAMPLE_DATA if SAMPLE_DATA.exists() else None)
if source is None:
    st.title("☕ Coffee Point Analytics")
    st.info("Upload an Excel file with the sheets **Orders**, **Inventory** and **Customers** to start.")
    st.stop()

try:
    orders_all, inventory, customers = load_data(source)
except Exception as exc:  # wrong sheets or columns
    st.error(f"Couldn't read this file: {exc}")
    st.stop()

with st.sidebar:
    st.caption("Using your uploaded file" if uploaded is not None else "Using the sample dataset")
    first, last = orders_all["Order_Date"].min().date(), orders_all["Order_Date"].max().date()
    date_range = st.date_input("Order dates", value=(first, last), min_value=first, max_value=last)
    categories = sorted(orders_all["Category"].dropna().unique())
    chosen = st.multiselect("Categories", categories, default=categories)

start, end = (date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (first, last))
orders = orders_all[
    orders_all["Order_Date"].dt.date.between(start, end) & orders_all["Category"].isin(chosen)
].copy()

if orders.empty:
    st.warning("No orders match these filters. Widen the date range or pick more categories.")
    st.stop()

# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------

if page == "Overview":
    page_header("☕ Coffee Point Analytics", f"{start:%d %b %Y} – {end:%d %b %Y} · {len(chosen)} categories")

    revenue = orders["Sales_Amount"].sum()
    n_orders = orders["Order_ID"].nunique()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Revenue", money(revenue), border=True)
    c2.metric("Orders", f"{n_orders:,}", border=True)
    c3.metric("Avg order value", f"${revenue / n_orders:,.2f}", border=True)
    c4.metric("Customers", orders["Customer_ID"].nunique(), border=True)
    c5.metric("Items sold", f"{orders['Quantity'].sum():,}", border=True)

    left, right = st.columns([2, 1])
    with left:
        weekly = orders.set_index("Order_Date").resample("W-MON", label="left", closed="left")["Sales_Amount"].sum().reset_index()
        fig = px.area(weekly, x="Order_Date", y="Sales_Amount", title="Weekly revenue",
                      labels={"Order_Date": "", "Sales_Amount": "Revenue ($)"})
        fig.update_traces(line_color=ACCENT, fillcolor="rgba(251,146,60,0.22)")
        st.plotly_chart(style(fig, legend=False), width="stretch")
    with right:
        by_cat = orders.groupby("Category")["Sales_Amount"].sum().reset_index()
        fig = px.pie(by_cat, names="Category", values="Sales_Amount", hole=0.55, title="Revenue by category",
                     color_discrete_sequence=PALETTE)
        fig.update_traces(textinfo="percent+label", textposition="outside")
        st.plotly_chart(style(fig, legend=False), width="stretch")

    left, right = st.columns(2)
    with left:
        top = orders.groupby("Product_Name")["Sales_Amount"].sum().nlargest(5).sort_values().reset_index()
        fig = px.bar(top, x="Sales_Amount", y="Product_Name", orientation="h", title="Top 5 products",
                     labels={"Sales_Amount": "Revenue ($)", "Product_Name": ""}, text_auto="$,.0f")
        fig.update_traces(marker_color=ACCENT)
        st.plotly_chart(style(fig, height=320, legend=False), width="stretch")
    with right:
        weekday = orders.assign(Day=orders["Order_Date"].dt.day_name()).groupby("Day")["Sales_Amount"].mean()
        weekday = weekday.reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]).reset_index()
        fig = px.bar(weekday, x="Day", y="Sales_Amount", title="Average order value by weekday",
                     labels={"Sales_Amount": "Avg order ($)", "Day": ""})
        fig.update_traces(marker_color="#FDBA74")
        st.plotly_chart(style(fig, height=320, legend=False), width="stretch")

    with st.expander("Preview the raw data"):
        t1, t2, t3 = st.tabs(["Orders", "Inventory", "Customers"])
        t1.dataframe(orders_all.head(50), width="stretch", hide_index=True)
        t2.dataframe(inventory, width="stretch", hide_index=True)
        t3.dataframe(customers, width="stretch", hide_index=True)


elif page == "ABC Analysis":
    page_header("🏷️ ABC Analysis", "Products ranked by revenue: A = first 70% of sales, B = next 20%, C = last 10%")
    abc = abc_table(orders)

    cols = st.columns(3)
    for col, cls, label in zip(cols, "ABC", ["High priority", "Medium priority", "Low priority"]):
        part = abc[abc["Class"] == cls]
        col.metric(f"Class {cls} · {label} · {part['Share'].sum():.0%} of revenue", f"{len(part)} products",
                   border=True)

    fig = go.Figure()
    fig.add_bar(x=abc["Product"], y=abc["Sales"], marker_color=[ABC_COLORS[c] for c in abc["Class"]],
                name="Revenue", hovertemplate="%{x}<br>$%{y:,.0f}<extra></extra>")
    fig.add_scatter(x=abc["Product"], y=abc["Cumulative"], yaxis="y2", mode="lines+markers",
                    line=dict(color="#374151", width=2), name="Cumulative share",
                    hovertemplate="%{y:.0%}<extra></extra>")
    for level in (0.7, 0.9):
        fig.add_hline(y=level, yref="y2", line_dash="dot", line_color="rgba(55,65,81,0.35)")
    fig.update_layout(title="Pareto chart", yaxis=dict(title="Revenue ($)"),
                      yaxis2=dict(overlaying="y", side="right", tickformat=".0%", range=[0, 1.05], showgrid=False,
                                  tickvals=[0, 0.5, 0.7, 0.9, 1]))
    st.plotly_chart(style(fig, height=420), width="stretch")

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Product classes")
        st.dataframe(
            abc, width="stretch", hide_index=True,
            column_config={
                "Sales": st.column_config.NumberColumn("Revenue", format="dollar"),
                "Share": st.column_config.ProgressColumn("Share", format="percent", min_value=0, max_value=abc["Share"].max(),
                                                         help="Share of total revenue"),
                "Cumulative": st.column_config.NumberColumn("Cumulative", format="percent"),
            },
        )
        csv_download(abc, "abc_analysis.csv")
    with right:
        st.subheader("What to do")
        with st.container(border=True):
            st.markdown("**🟠 Class A: protect**\n\nNever run out. Feature them in marketing and watch demand closely.")
        with st.container(border=True):
            st.markdown("**🟡 Class B: grow**\n\nKeep moderate stock and look for ways to move them up to A.")
        with st.container(border=True):
            st.markdown("**⚪ Class C: trim**\n\nKeep stock low and consider replacing the weakest items.")


elif page == "FRM Analysis":
    page_header("👥 FRM Analysis", "Customers scored 1–4 on Recency, Frequency and Monetary value, then grouped into segments")
    if orders["Customer_ID"].nunique() < 4:
        st.info("FRM scoring splits customers into quartiles, so it needs at least 4 customers. "
                "Widen the date range or pick more categories.")
        st.stop()
    frm = frm_table(orders)
    counts = frm["Segment"].value_counts().reindex(SEGMENT_ORDER, fill_value=0)

    cols = st.columns(6)
    for col, seg in zip(cols, SEGMENT_ORDER):
        col.metric(seg, int(counts[seg]), border=True)

    left, right = st.columns([3, 2])
    with left:
        fig = px.scatter(frm, x="Recency", y="Monetary", size="Frequency", color="Segment",
                         color_discrete_map=SEGMENT_COLORS, category_orders={"Segment": SEGMENT_ORDER},
                         hover_data={"Customer_ID": True, "FRM_Score": True},
                         labels={"Recency": "Days since last order", "Monetary": "Total spent ($)"},
                         title="Customer map (bubble size = number of orders)")
        st.plotly_chart(style(fig, height=430), width="stretch")
    with right:
        seg_df = counts[counts > 0].reset_index()
        seg_df.columns = ["Segment", "Customers"]
        fig = px.pie(seg_df, names="Segment", values="Customers", hole=0.55, title="Segment mix",
                     color="Segment", color_discrete_map=SEGMENT_COLORS)
        fig.update_traces(textinfo="value+percent")
        st.plotly_chart(style(fig, height=430), width="stretch")

    st.subheader("Playbook")
    playbook = {
        "VIPs": ("R 4 · F 3–4 · M 3–4", "Your best customers: recent, frequent and high-spending.",
                 "Reward with VIP perks and exclusive offers; ask for reviews and referrals."),
        "Loyal Customers": ("R 3–4 · F 3–4", "Regular buyers who could spend more.",
                            "Cross-sell and upsell; keep them engaged with loyalty rewards."),
        "Potential Loyalists": ("R 3–4 · F 2–3", "Recent customers showing promise.",
                                "Nurture with welcome offers and a loyalty programme."),
        "Need Attention": ("R 2 · F 2–3", "Haven't bought recently and may drift away.",
                           "Send personalised reminders and fix any past issues."),
        "At Risk": ("R 1 · F 2–3", "Used to buy, now gone quiet.",
                    "Run win-back campaigns with a clear incentive."),
        "Lost Customers": ("Everything else", "Inactive for a long time or bought rarely.",
                           "Re-engage only with strong offers; focus budget on better segments."),
    }
    tabs = st.tabs([f"{seg} ({int(counts[seg])})" for seg in SEGMENT_ORDER])
    for tab, seg in zip(tabs, SEGMENT_ORDER):
        rule, who, action = playbook[seg]
        with tab:
            a, b = st.columns([2, 3])
            a.markdown(f"**Rule:** {rule}\n\n**Who:** {who}\n\n**Action:** {action}")
            members = frm[frm["Segment"] == seg][["Customer_ID", "Recency", "Frequency", "Monetary", "FRM_Score"]]
            if members.empty:
                b.caption("No customers in this segment for the current filters.")
            else:
                b.dataframe(members, width="stretch", hide_index=True,
                            column_config={"Monetary": st.column_config.NumberColumn("Monetary", format="dollar")})

    csv_download(frm, "frm_segments.csv")


elif page == "Sales Trends":
    page_header("📈 Sales Trends", "Revenue over time, with a 7-day moving average to smooth out daily noise")
    view = st.segmented_control("View", ["Daily", "Weekly"], default="Daily", label_visibility="collapsed") or "Daily"

    if view == "Daily":
        daily = orders.groupby(orders["Order_Date"].dt.date)["Sales_Amount"].sum()
        daily.index = pd.to_datetime(daily.index)
        daily = daily.asfreq("D", fill_value=0).reset_index()
        daily.columns = ["Date", "Revenue"]
        daily["7-day average"] = daily["Revenue"].rolling(7, min_periods=1).mean()
        fig = go.Figure()
        fig.add_bar(x=daily["Date"], y=daily["Revenue"], name="Daily revenue", marker_color="#FED7AA")
        fig.add_scatter(x=daily["Date"], y=daily["7-day average"], name="7-day average",
                        line=dict(color=ACCENT, width=3))
        fig.update_layout(title="Daily revenue", yaxis_title="Revenue ($)")
        best = daily.loc[daily["Revenue"].idxmax()]
        c1, c2, c3 = st.columns(3)
        c1.metric("Average per day", money(daily["Revenue"].mean()), border=True)
        c2.metric(f"Best day · {best['Date']:%d %b %Y}", money(best["Revenue"]), border=True)
        c3.metric("Orders per day", f"{len(orders) / len(daily):.1f}", border=True)
    else:
        weekly = orders.assign(Week=orders["Order_Date"].dt.to_period("W-SUN").dt.start_time)
        weekly = weekly.groupby("Week")["Sales_Amount"].sum().reset_index()
        weekly["Change"] = weekly["Sales_Amount"].pct_change()
        fig = px.bar(weekly, x="Week", y="Sales_Amount", title="Weekly revenue",
                     labels={"Sales_Amount": "Revenue ($)", "Week": "Week starting"}, text_auto="$,.0f")
        fig.update_traces(marker_color=ACCENT)
        last = weekly.iloc[-1]
        c1, c2, c3 = st.columns(3)
        c1.metric("Average per week", money(weekly["Sales_Amount"].mean()), border=True)
        c2.metric("Best week", money(weekly["Sales_Amount"].max()), border=True)
        c3.metric("Latest week", money(last["Sales_Amount"]),
                  f"{last['Change']:+.0%} vs previous" if pd.notna(last["Change"]) else None, border=True)
    st.plotly_chart(style(fig, height=420), width="stretch")

    by_cat = orders.assign(Week=orders["Order_Date"].dt.to_period("W-SUN").dt.start_time)
    by_cat = by_cat.groupby(["Week", "Category"])["Sales_Amount"].sum().reset_index()
    fig = px.area(by_cat, x="Week", y="Sales_Amount", color="Category", title="Weekly revenue by category",
                  labels={"Sales_Amount": "Revenue ($)", "Week": ""}, color_discrete_sequence=PALETTE)
    st.plotly_chart(style(fig, height=360), width="stretch")


elif page == "Inventory":
    page_header("📦 Inventory", "Current stock by product and category, with low-stock alerts")
    threshold = st.slider("Low-stock threshold (units)", 5, 60, 30, step=5)
    inv = inventory.copy()
    inv["Status"] = inv["Stock"].apply(lambda s: "Low stock" if s < threshold else "OK")
    low = inv[inv["Status"] == "Low stock"].sort_values("Stock")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Products", len(inv), border=True)
    c2.metric("Units in stock", f"{inv['Stock'].sum():,}", border=True)
    c3.metric("Low-stock products", len(low), border=True)
    c4.metric(f"Lowest stock · {inv.loc[inv['Stock'].idxmin(), 'Product_Name']}", f"{inv['Stock'].min()} units",
              border=True)

    left, right = st.columns([2, 1])
    with left:
        fig = px.bar(inv.sort_values("Stock"), x="Stock", y="Product_Name", color="Category", orientation="h",
                     title="Stock by product", labels={"Product_Name": "", "Stock": "Units"},
                     color_discrete_sequence=PALETTE)
        fig.update_yaxes(categoryorder="total ascending")
        fig.add_vline(x=threshold, line_dash="dot", line_color="#DC2626",
                      annotation_text="low-stock line", annotation_position="top")
        st.plotly_chart(style(fig, height=480), width="stretch")
    with right:
        cat = inv.groupby("Category")["Stock"].sum().reset_index()
        fig = px.pie(cat, names="Category", values="Stock", hole=0.55, title="Stock by category",
                     color_discrete_sequence=PALETTE)
        fig.update_traces(textinfo="value+label")
        st.plotly_chart(style(fig, height=300, legend=False), width="stretch")
        if low.empty:
            st.success("No products below the threshold.")
        else:
            st.error(f"{len(low)} product{'s' if len(low) > 1 else ''} need{'' if len(low) > 1 else 's'} restocking")
            st.dataframe(low[["Product_Name", "Category", "Stock"]], width="stretch", hide_index=True)


elif page == "Customers":
    page_header("🧾 Customers", "Total spending and most recent purchase per customer")
    cust = customers.sort_values("Total_Spent", ascending=False)

    c1, c2, c3 = st.columns(3)
    c1.metric("Customers", len(cust), border=True)
    c2.metric("Average spend", money(cust["Total_Spent"].mean()), border=True)
    c3.metric(f"Top customer · #{int(cust.iloc[0]['Customer_ID'])}", money(cust.iloc[0]["Total_Spent"]), border=True)

    left, right = st.columns([3, 2])
    with left:
        fig = px.bar(cust, x=cust["Customer_ID"].astype(str), y="Total_Spent", title="Total spending per customer",
                     labels={"x": "Customer", "Total_Spent": "Total spent ($)"})
        fig.update_traces(marker_color=ACCENT)
        fig.add_hline(y=cust["Total_Spent"].mean(), line_dash="dot", annotation_text="average")
        fig.update_xaxes(type="category")
        st.plotly_chart(style(fig, height=400, legend=False), width="stretch")
    with right:
        st.subheader("Most recent purchases")
        recent = customers.sort_values("Last_Purchase_Date", ascending=False)
        st.dataframe(recent, width="stretch", hide_index=True, height=360,
                     column_config={
                         "Last_Purchase_Date": st.column_config.DateColumn("Last purchase", format="D MMM YYYY"),
                         "Total_Spent": st.column_config.NumberColumn("Total spent", format="dollar"),
                     })
    csv_download(customers, "customers.csv")
