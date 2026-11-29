"""Build the Power BI data file for the Coffee Point dashboard.

Reads data/Coffee_Point_Data.xlsx and writes powerbi/coffee_point_powerbi.xlsx with
ready-to-use tables. ABC classes and FRM segments are calculated here with the same
rules as app.py, so Power BI shows the same results as the Streamlit app.

    python powerbi/export_powerbi_data.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "Coffee_Point_Data.xlsx"
TARGET = Path(__file__).resolve().parent / "coffee_point_powerbi.xlsx"

sheets = pd.read_excel(SOURCE, sheet_name=["Orders", "Inventory", "Customers"])
orders, products, customers = sheets["Orders"], sheets["Inventory"], sheets["Customers"]

# --- Orders: one row per order, with revenue and product details -------------
orders["Order_Date"] = pd.to_datetime(orders["Order_Date"]).dt.normalize()
orders["Sales_Amount"] = orders["Quantity"] * orders["Price"]
orders = orders.merge(products[["Product_ID", "Product_Name", "Category"]], on="Product_ID", how="left")

# --- ABC: products ranked by revenue, cut at 70% / 90% ------------------------
abc = (orders.groupby(["Product_ID", "Product_Name", "Category"], as_index=False)["Sales_Amount"].sum()
       .sort_values("Sales_Amount", ascending=False).reset_index(drop=True))
abc["Rank"] = abc.index + 1
abc["Share"] = abc["Sales_Amount"] / abc["Sales_Amount"].sum()
abc["Cumulative_Share"] = abc["Share"].cumsum()
abc["ABC_Class"] = pd.cut(abc["Cumulative_Share"], bins=[0, 0.7, 0.9, 1.0000001], labels=["A", "B", "C"]).astype(str)
abc = abc.rename(columns={"Sales_Amount": "Revenue"})

# --- FRM: Recency / Frequency / Monetary quartile scores and segments ---------
last_day = orders["Order_Date"].max()
frm = orders.groupby("Customer_ID").agg(
    Recency=("Order_Date", lambda x: (last_day - x.max()).days),
    Frequency=("Order_ID", "count"),
    Monetary=("Sales_Amount", "sum"),
).reset_index()
frm["R_Score"] = pd.qcut(frm["Recency"], q=4, labels=[4, 3, 2, 1]).astype(int)
frm["F_Score"] = pd.qcut(frm["Frequency"], q=4, labels=[1, 2, 3, 4]).astype(int)
frm["M_Score"] = pd.qcut(frm["Monetary"], q=4, labels=[1, 2, 3, 4]).astype(int)
frm["FRM_Score"] = frm["R_Score"].astype(str) + frm["F_Score"].astype(str) + frm["M_Score"].astype(str)


def segment(r, f, m):
    if r == 4 and f >= 3 and m >= 3:
        return "VIPs"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r >= 3 and f >= 2:
        return "Potential Loyalists"
    if r == 2 and f >= 2:
        return "Need Attention"
    if r == 1 and f >= 2:
        return "At Risk"
    return "Lost Customers"


frm["Segment"] = [segment(r, f, m) for r, f, m in zip(frm["R_Score"], frm["F_Score"], frm["M_Score"])]
segment_order = ["VIPs", "Loyal Customers", "Potential Loyalists", "Need Attention", "At Risk", "Lost Customers"]
frm["Segment_Order"] = frm["Segment"].map({s: i + 1 for i, s in enumerate(segment_order)})

# --- Segment playbook (for a table or tooltip on the FRM page) ---------------
playbook = pd.DataFrame({
    "Segment": segment_order,
    "Segment_Order": range(1, 7),
    "Rule": ["R 4 · F 3–4 · M 3–4", "R 3–4 · F 3–4", "R 3–4 · F 2–3", "R 2 · F 2–3", "R 1 · F 2–3", "Everything else"],
    "Action": [
        "Reward with VIP perks and exclusive offers; ask for reviews and referrals.",
        "Cross-sell and upsell; keep them engaged with loyalty rewards.",
        "Nurture with welcome offers and a loyalty programme.",
        "Send personalised reminders and fix any past issues.",
        "Run win-back campaigns with a clear incentive.",
        "Re-engage only with strong offers; focus budget on better segments.",
    ],
})

# --- Calendar: one row per day, for time intelligence in DAX -----------------
dates = pd.date_range(orders["Order_Date"].min(), orders["Order_Date"].max(), freq="D")
calendar = pd.DataFrame({"Date": dates})
calendar["Year"] = calendar["Date"].dt.year
calendar["Month"] = calendar["Date"].dt.strftime("%b %Y")
calendar["Month_Start"] = calendar["Date"].dt.to_period("M").dt.start_time
calendar["Week_Start"] = calendar["Date"].dt.to_period("W-SUN").dt.start_time
calendar["Weekday"] = calendar["Date"].dt.day_name()
calendar["Weekday_Number"] = calendar["Date"].dt.dayofweek + 1  # Monday = 1, for sorting

customers["Last_Purchase_Date"] = pd.to_datetime(customers["Last_Purchase_Date"]).dt.normalize()
customers["Total_Spent"] = customers["Total_Spent"].round(2)

with pd.ExcelWriter(TARGET, engine="openpyxl") as xl:
    orders.to_excel(xl, sheet_name="Orders", index=False)
    products.to_excel(xl, sheet_name="Products", index=False)
    customers.to_excel(xl, sheet_name="Customers", index=False)
    abc.to_excel(xl, sheet_name="ABC", index=False)
    frm.to_excel(xl, sheet_name="FRM", index=False)
    playbook.to_excel(xl, sheet_name="Segment_Playbook", index=False)
    calendar.to_excel(xl, sheet_name="Calendar", index=False)

print(f"Wrote {TARGET.relative_to(ROOT)}")
for name, df in [("Orders", orders), ("Products", products), ("Customers", customers), ("ABC", abc),
                 ("FRM", frm), ("Segment_Playbook", playbook), ("Calendar", calendar)]:
    print(f"  {name:17s} {len(df):4d} rows  {list(df.columns)}")
