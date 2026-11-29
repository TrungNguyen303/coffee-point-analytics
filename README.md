# ☕ Coffee Point Analytics

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

A **Streamlit** dashboard for a small coffee shop. It covers product prioritization
(**ABC analysis**), customer segmentation (**FRM / RFM analysis**), sales trends,
inventory levels and customer spending. Upload your own Excel file or try it with the
bundled sample data.

Python course project by **Trung Nguyen Van**.

<p align="center">
  <img src="images/app_home.jpg" alt="Coffee Point app home page with sidebar navigation and data previews" width="760">
</p>

## Quick start

```bash
git clone https://github.com/TrungNguyen303/coffee-point-analytics.git
cd coffee-point-analytics
pip install -r requirements.txt
streamlit run app.py
```

Then tick **"Or use the sample dataset"**, or upload your own `.xlsx` file, and pick a page
from the sidebar.

## Features

| Page | What it shows |
|---|---|
| **Home** | Previews of the Orders, Inventory and Customers sheets |
| **ABC Analysis** | Ranks products by revenue and labels them A / B / C, with stocking advice for each class |
| **FRM Analysis** | Scores customers on Recency, Frequency and Monetary value, then splits them into six segments with a playbook for each |
| **Sales Trends** | Daily and ISO-week revenue lines |
| **Inventory Status** | Stock per product and per category (Coffee, Tea, Cakes) |
| **Customer Behavior** | Total spend per customer and most recent purchase dates |

## Analyses

### ABC analysis: which products matter most?

Products are sorted by revenue and split at **70% / 90%** of cumulative sales:

| Class | Share of revenue | Products (sample data) | Action |
|:---:|---|:---:|---|
| **A** | First 70% | 7 | Never run out; prioritize in marketing |
| **B** | Next 20% | 4 | Moderate stock; look for growth |
| **C** | Last 10% | 4 | Minimize stock; consider replacing |

<p align="center"><img src="images/abc_analysis.png" alt="ABC analysis bar chart of revenue per product colored by class" width="850"></p>

### FRM analysis: who are our customers?

Each customer gets a 1 to 4 quartile score for **Recency** (days since last order),
**Frequency** (number of orders) and **Monetary** value (total spend). The score combination
maps to a segment:

| Segment | Rule | Playbook |
|---|---|---|
| **VIPs** | R = 4, F ≥ 3, M ≥ 3 | Exclusive offers, referral programs |
| **Loyal Customers** | R ≥ 3, F ≥ 3 | Cross-sell, upsell, loyalty rewards |
| **Potential Loyalists** | R ≥ 3, F ≥ 2 | Welcome offers, nurture campaigns |
| **Need Attention** | R = 2, F ≥ 2 | Personalized reminders |
| **At Risk** | R = 1, F ≥ 2 | Win-back discounts |
| **Lost Customers** | Everything else | Re-engage only with strong offers |

<p align="center">
  <img src="images/frm_scatter.png" alt="Scatter plot of customers by recency and monetary value, colored by segment" width="49%">
  <img src="images/frm_segments.png" alt="Pie chart of customer segment shares" width="49%">
</p>

### Sales trends and inventory

<p align="center">
  <img src="images/sales_weekly.png" alt="Weekly revenue line chart" width="49%">
  <img src="images/inventory_category.png" alt="Stock by product category bar chart" width="49%">
</p>

## Data

The app expects an Excel workbook with three sheets:

| Sheet | Columns |
|---|---|
| `Orders` | `Order_ID`, `Order_Date`, `Customer_ID`, `Product_ID`, `Quantity`, `Price` |
| `Inventory` | `Product_ID`, `Product_Name`, `Category`, `Stock` |
| `Customers` | `Customer_ID`, `Last_Purchase_Date`, `Total_Spent` |

The bundled [`data/Coffee_Point_Data.xlsx`](data/Coffee_Point_Data.xlsx) is **simulated**:
100 orders from 30 Sep 2024 to 7 Jan 2025, 15 products and 20 customers, about $12,000 in
revenue. To recreate it (fixed seed, so the output is the same every run):

```bash
python generate_data.py
```

## Project structure

```
.
├── app.py                         # Streamlit dashboard
├── generate_data.py               # builds the simulated dataset
├── data/Coffee_Point_Data.xlsx
├── notebooks/
│   ├── coffee_point_analysis.ipynb    # exploratory analysis (data simulation, ABC, FRM, trends)
│   └── streamlit_app_notebook.ipynb   # original app development notebook
├── images/                        # README screenshots and charts
└── requirements.txt
```

## Notes and limitations

- The sample data is random, so the segments and ABC classes show how the method works,
  not real customer behavior. With this sample, no customer qualifies as a VIP.
- Segments depend on Frequency, so a customer who ordered very recently but rarely falls
  into **Lost Customers**. In the sample, a customer who ordered on the last day lands
  there. A "New Customers" rule would fix this.
- FRM is the same idea as the more commonly named **RFM** analysis.
