# Coffee Point in Power BI: build guide

Everything you need to rebuild the Streamlit dashboard as a Power BI report, with the same
data, the same results and the same light-orange look.

| File | What it is |
|---|---|
| `coffee_point_powerbi.xlsx` | All tables, ready to load (ABC classes and FRM segments already calculated) |
| `coffee_point_theme.json` | Light-orange report theme |
| `measures.dax` | DAX measures to paste in |
| `export_powerbi_data.py` | Rebuilds the Excel file from `data/Coffee_Point_Data.xlsx` |

**Time:** about 1.5 to 2 hours. **Needs:** Power BI Desktop (Windows).

---

## 1. Load the data (5 min)

1. **Home → Get data → Excel workbook** → pick `coffee_point_powerbi.xlsx`.
2. Tick all 7 sheets: `Orders`, `Products`, `Customers`, `ABC`, `FRM`, `Segment_Playbook`, `Calendar` → **Load**.
3. Check the types in **Table view**: dates are *Date*, money columns are *Decimal number*,
   `Share` and `Cumulative_Share` are *Percentage*.

## 2. Model and relationships (10 min)

In **Model view**, drag to create these relationships (all one-to-many, single direction):

| From (one side) | To (many side) |
|---|---|
| `Calendar[Date]` | `Orders[Order_Date]` |
| `Products[Product_ID]` | `Orders[Product_ID]` |
| `Products[Product_ID]` | `ABC[Product_ID]` |
| `Segment_Playbook[Segment]` | `FRM[Segment]` |

Then:
- Select the **Calendar** table → **Table tools → Mark as date table** → `Date`.
- Sort `Calendar[Weekday]` by `Weekday_Number`, and `FRM[Segment]` and `Segment_Playbook[Segment]` by
  `Segment_Order` (**Column tools → Sort by column**).
- Hide helper columns from report view: `Weekday_Number`, `Segment_Order`, the ID columns.

> The ABC and FRM tables are calculated on the full date range, the same as the course
> project. The date and category filters change everything else.

## 3. Theme and measures (10 min)

1. **View → Themes → Browse for themes** → `coffee_point_theme.json`.
2. **Modeling → New parameter → Numeric range**: name `Low Stock Threshold`, 5 to 60,
   increment 5, default **30**. Keep "Add slicer to this page" ticked; you'll move it to the Inventory page.
3. **Modeling → New measure** for each measure in `measures.dax` (paste one at a time).
4. Format the measures: `Revenue`, `Avg Order Value`, `Best Day Revenue` and other money as
   **Currency, 0 decimals**; `Revenue WoW %`, `ABC Revenue Share` and `Segment Share` as **Percentage, 0 decimals**.

## 4. Pages

Set every page to **16:9 (1280 × 720)** in **Format → Canvas settings**. Use the same layout grid
on every page:

```
┌──────────┬─────────────────────────────────────────────────┐
│          │  Title + one-line subtitle (text box)           │
│ Nav bar  ├─────────┬─────────┬─────────┬─────────┬─────────┤
│ (buttons)│  Card   │  Card   │  Card   │  Card   │  Card   │
│          ├─────────┴─────────┴───────┬─┴─────────┴─────────┤
│ Filters: │  Main chart (≈ 2/3)       │  Side chart (≈ 1/3) │
│  dates   │                           │                     │
│  category├───────────────────────────┴─────────────────────┤
│          │  Detail table or second chart row               │
└──────────┴─────────────────────────────────────────────────┘
```

**Left panel (copy to every page):** a rectangle shape filled `#FFF1E3`, about 200 px wide, with:
- a text box "☕ Coffee Point" and "Sales, product and customer analytics"
- **Insert → Buttons → Navigator → Page navigator** (vertical, selected-page fill `#FB923C`)
- a **Date** slicer on `Calendar[Date]` (style: *Between*) and a **Category** slicer on `Products[Category]` (style: *Tile* or *Dropdown*)
- **View → Sync slicers** so both filters apply on every page.

### 🏠 Overview
- **Cards (5):** `Revenue`, `Order Count`, `Avg Order Value`, `Customer Count`, `Items Sold` (use the *Card (new)* visual for rounded borders).
- **Area chart:** X `Calendar[Week_Start]`, Y `Revenue`. Colour `#FB923C`, transparency 70%. Title "Weekly revenue".
- **Donut:** Legend `Products[Category]`, Values `Revenue`. Inner radius 60%, labels "Category, percent of total".
- **Bar chart (horizontal):** Y `Orders[Product_Name]`, X `Revenue`, **Top N = 5** filter on Product_Name by `Revenue`. Data labels on.
- **Column chart:** X `Calendar[Weekday]`, Y `Avg Order Value`. Colour `#FDBA74`.

### 🏷️ ABC Analysis
- **Cards (3):** `ABC Products`, each with a page-level filter `ABC[ABC_Class]` = A, B or C.
  Card titles: "Class A · High priority", "Class B · Medium priority", "Class C · Low priority".
  Add `ABC Revenue Share` as the card's reference label (*Card (new) → Reference labels*).
- **Line and clustered column chart (the Pareto):** X `ABC[Product_Name]` (sort by `Revenue`, descending),
  Column Y `Revenue`, Line Y `ABC Cumulative Share`, Column legend `ABC[ABC_Class]`.
  Colours: A `#F97316`, B `#FDBA74`, C `#FEE2C5`; line `#374151`.
  Add constant lines at **0.7** and **0.9** on the secondary axis (*Analytics pane*, dotted grey).
- **Table:** `Product_Name`, `Revenue`, `Share` (**Cell elements → Data bars**, orange), `Cumulative_Share`, `ABC_Class`.
- **Three text boxes** with advice: **🟠 A: protect** (never run out, feature in marketing) ·
  **🟡 B: grow** (moderate stock, push towards A) · **⚪ C: trim** (low stock, replace the weakest).

### 👥 FRM Analysis
- **Cards (6):** `Segment Customers` filtered to each segment (VIPs, Loyal, Potential Loyalists, Need Attention, At Risk, Lost).
- **Scatter chart:** X `FRM[Recency]` (*Don't summarize*), Y `FRM[Monetary]`, Size `FRM[Frequency]`,
  Legend `FRM[Segment]`, Values `FRM[Customer_ID]`. Axis titles "Days since last order" and "Total spent ($)".
- **Donut:** Legend `FRM[Segment]`, Values `Segment Customers`.
- Segment colours (*Format → Slices / Markers*): VIPs `#F97316`, Loyal `#FB923C`,
  Potential `#FCD34D`, Need Attention `#FDBA74`, At Risk `#F87171`, Lost `#D6CFC7`.
- **Table "Playbook":** `Segment_Playbook[Segment]`, `Rule`, `Action`, plus the `Segment Customers` measure.
- **Table "Customers in segment":** `FRM[Customer_ID]`, `Recency`, `Frequency`, `Monetary`, `FRM_Score`.
  Clicking a segment in the donut or playbook filters it automatically.

### 📈 Sales Trends
- **Cards (3):** `Revenue` ÷ days (or `Avg Order Value`), `Best Day Revenue`, `Revenue WoW %`
  (conditional font colour: green above 0, red below).
- **Line and clustered column chart:** X `Calendar[Date]`, Columns `Revenue` (`#FED7AA`),
  Line `Revenue 7-Day Avg` (`#F97316`, width 3).
- **Stacked area chart:** X `Calendar[Week_Start]`, Y `Revenue`, Legend `Products[Category]`.
- Optional: a **bookmark toggle** "Daily / Weekly" that swaps the X axis to `Calendar[Week_Start]`.

### 📦 Inventory
- Move the **Low Stock Threshold** slicer here (*Single value* style).
- **Cards (4):** `Products` count (`COUNTROWS(Products)` or count of `Product_ID`), `Units In Stock`,
  `Low Stock Products`, and lowest stock (`Stock` with *Minimum*).
- **Bar chart (horizontal):** Y `Products[Product_Name]`, X `Stock`, sorted ascending.
  **Data colours → fx → Field value → `Stock Bar Colour`** so low-stock bars turn red.
  Add an X-axis constant line bound to `Low Stock Threshold Value` (dotted red).
- **Donut:** Legend `Products[Category]`, Values `Stock`.
- **Table "Needs restocking":** `Product_Name`, `Category`, `Stock`, filtered on `Is Low Stock` = 1.

### 🧾 Customers
- **Cards (3):** count of `Customers[Customer_ID]`, `Avg Customer Spend`, `Top Customer Spend`.
- **Column chart:** X `Customers[Customer_ID]` (*Type: Categorical*, sorted by `Total_Spent` descending),
  Y `Total_Spent`, with an **Average line** from the Analytics pane.
- **Table:** `Customer_ID`, `Last_Purchase_Date` (sorted newest first), `Total_Spent`.

## 5. Polish checklist

- [ ] Same title position, card row and margins on every page (use **Format → Align / Distribute**).
- [ ] Every visual has a clear title; no "Sum of …" auto-titles left.
- [ ] Axis gridlines light; data labels only where they help.
- [ ] Tooltips: add `Revenue` and `Order Count` to chart tooltips.
- [ ] **Edit interactions** so slicers in the left panel don't filter the navigation buttons.
- [ ] Hide the `Segment_Playbook` and `Calendar` tables' unused columns.

## 6. Share it

- Save as `powerbi/Coffee_Point_Dashboard.pbix` and commit it to the repo.
- Export **File → Export → PDF** and take a screenshot of each page for the README.
- **Public link:** sign in to Power BI with a work or school account, **Publish** to a workspace,
  then **File → Embed report → Publish to web (public)**. This only works if the organisation allows
  "Publish to web"; if it's blocked, share the PDF and screenshots instead.
