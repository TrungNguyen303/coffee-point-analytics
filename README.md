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
  <img src="images/app-overview.jpg" alt="Coffee Point overview page: KPI cards for revenue, orders, average order value, customers and items sold, a weekly revenue chart, revenue by category, top products and average order by weekday" width="900">
</p>

## Quick start

```bash
git clone https://github.com/TrungNguyen303/coffee-point-analytics.git
cd coffee-point-analytics
pip install -r requirements.txt
streamlit run app.py
```

The app opens with the bundled sample data. Upload your own `.xlsx` file in the sidebar to
analyse your shop instead.

## Features

| Page | What it shows |
|---|---|
| **🏠 Overview** | KPI cards (revenue, orders, average order value, customers, items sold), weekly revenue, revenue by category, top 5 products, average order by weekday, raw-data preview |
| **🏷️ ABC Analysis** | Pareto chart with the 70% / 90% cut-offs, class cards, a product table with share bars, and advice per class |
| **👥 FRM Analysis** | Segment counts, a customer map, the segment mix, and a playbook tab per segment listing its customers |
| **📈 Sales Trends** | Daily revenue with a 7-day moving average, or weekly revenue with week-over-week change, plus revenue by category |
| **📦 Inventory** | Stock by product and category with an adjustable low-stock threshold and a restock list |
| **🧾 Customers** | Total spend per customer against the average, and most recent purchases |

**Across the app:**
- Filter every page by date range and product category from the sidebar.
- Download the ABC, FRM and customer tables as CSV.
- Open any page directly with a link, for example `?page=abc` or `?page=frm`.
- Use a light-orange theme with consistent chart colours.

## Analyses

### ABC analysis: which products matter most?

Products are sorted by revenue and split at **70% / 90%** of cumulative sales:

| Class | Share of revenue | Products (sample data) | Action |
|:---:|---|:---:|---|
| **A** | First 70% | 7 | Never run out; prioritize in marketing |
| **B** | Next 20% | 4 | Moderate stock; look for growth |
| **C** | Last 10% | 4 | Minimize stock; consider replacing |

<p align="center"><img src="images/app-abc.jpg" alt="ABC Analysis page: class cards, a Pareto chart of revenue per product with the cumulative share line and 70% and 90% cut-offs, and the product table" width="900"></p>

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

<p align="center"><img src="images/app-frm.jpg" alt="FRM Analysis page: segment count cards, a customer map of recency against total spend, the segment mix donut and the playbook tabs" width="900"></p>

### Sales trends and inventory

<p align="center">
  <img src="images/app-trends.jpg" alt="Sales Trends page: daily revenue bars with a 7-day moving average line" width="49%">
  <img src="images/app-inventory.jpg" alt="Inventory page: stock by product with a low-stock line, stock by category and a restock list" width="49%">
</p>

## Power BI version

The [`powerbi/`](powerbi) folder has everything to rebuild this dashboard in Power BI: a ready-to-load data file (ABC classes and FRM segments already calculated), a light-orange theme, DAX measures and a page-by-page [build guide](powerbi/BUILD_GUIDE.md).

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
├── .streamlit/config.toml         # light-orange theme
├── powerbi/                       # Power BI data, theme, DAX measures and build guide
├── images/                        # README screenshots
└── requirements.txt
```

## Notes and limitations

- The sample data is random, so the segments and ABC classes show how the method works,
  not real customer behavior. With this sample, no customer qualifies as a VIP.
- Segments depend on Frequency, so a customer who ordered very recently but rarely falls
  into **Lost Customers**. In the sample, a customer who ordered on the last day lands
  there. A "New Customers" rule would fix this.
- FRM is the same idea as the more commonly named **RFM** analysis.
