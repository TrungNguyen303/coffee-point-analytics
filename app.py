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

COFFEE = "#6F4E37"
PALETTE = ["#6F4E37", "#C08552", "#E6B17E", "#8C9A5B", "#5B7C99", "#B5485E", "#A39382"]
ABC_COLORS = {"A": "#6F4E37", "B": "#C08552", "C": "#E6CBA8"}
SEGMENT_COLORS = {
    "VIPs": "#6F4E37",
    "Loyal Customers": "#C08552",
    "Potential Loyalists": "#8C9A5B",
    "Need Attention": "#E6B17E",
    "At Risk": "#B5485E",
    "Lost Customers": "#A39382",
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
# Sidebar: data source, navigation, filters
# --------------------------------------------------------------------------

# page name -> (menu label, URL slug)
PAGES = {
    "Overview": ("🏠  Overview", "overview"),
}

with st.sidebar:
    st.markdown("## ☕ Coffee Point")
    st.caption("Sales, product and customer analytics")

    page = st.radio("Navigate", list(PAGES), format_func=lambda p: PAGES[p][0], label_visibility="collapsed")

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
        fig.update_traces(line_color=COFFEE, fillcolor="rgba(111,78,55,0.18)")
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
        fig.update_traces(marker_color=COFFEE)
        st.plotly_chart(style(fig, height=320, legend=False), width="stretch")
    with right:
        weekday = orders.assign(Day=orders["Order_Date"].dt.day_name()).groupby("Day")["Sales_Amount"].mean()
        weekday = weekday.reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]).reset_index()
        fig = px.bar(weekday, x="Day", y="Sales_Amount", title="Average order value by weekday",
                     labels={"Sales_Amount": "Avg order ($)", "Day": ""})
        fig.update_traces(marker_color="#C08552")
        st.plotly_chart(style(fig, height=320, legend=False), width="stretch")

    with st.expander("Preview the raw data"):
        t1, t2, t3 = st.tabs(["Orders", "Inventory", "Customers"])
        t1.dataframe(orders_all.head(50), width="stretch", hide_index=True)
        t2.dataframe(inventory, width="stretch", hide_index=True)
        t3.dataframe(customers, width="stretch", hide_index=True)
