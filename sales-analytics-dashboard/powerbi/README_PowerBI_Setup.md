# Power BI Dashboard — Setup Guide

Power BI's `.pbix` file format is a proprietary binary that can only be
authored inside the Power BI Desktop application, so it can't be generated
directly. This guide gets you from the project's data to a finished
dashboard in Power BI Desktop in about 20–30 minutes.

## 1. Get Power BI Desktop
Free download: https://powerbi.microsoft.com/desktop/ (Windows only).

## 2. Connect your data source
You have two options — pick one:

**Option A — SQLite database (recommended, matches the SQL star schema)**
1. Install the free "SQLite ODBC Driver" (search "SQLite ODBC driver
   download"), or use Power BI's built-in **ODBC** connector after
   registering a DSN pointing to `data/sales_analytics.db`.
2. Power BI Desktop → **Get Data → ODBC** → select the DSN → load the five
   tables: `fact_sales`, `dim_customer`, `dim_product`, `dim_region`,
   `dim_date`.

**Option B — CSV / Excel (fastest, no driver needed)**
1. Power BI Desktop → **Get Data → Text/CSV** → select
   `data/cleaned_sales_data.csv` (or **Get Data → Excel** →
   `excel/Sales_Analytics_Workbook.xlsx`, "Sales Data" sheet).
2. This loads one flat table instead of a star schema — simpler, but you'll
   skip step 3 below (no relationships needed) and adjust DAX measures to
   reference the flat table's column names instead of `fact_sales[...]`.

## 3. Build relationships (Option A only)
Power BI usually auto-detects them from Power Query, but confirm in
**Model view**:
- `dim_customer[customer_id]` (1) → `fact_sales[customer_id]` (*)
- `dim_product[product_id]` (1) → `fact_sales[product_id]` (*)
- `dim_region[region_id]` (1) → `fact_sales[region_id]` (*)
- `dim_date[date_id]` (1) → `fact_sales[date_id]` (*)

Then right-click `dim_date` → **Mark as date table** → select
`full_date`.

## 4. Add the DAX measures
Open `DAX_measures.txt` in this folder and paste each measure in as a
**New Measure** on `fact_sales` (Home ribbon → New Measure). Copy the
formula exactly, one measure per click of "New Measure".

## 5. Build the report pages
A typical 3-page layout that maps cleanly onto the résumé bullet points:

**Page 1 — Executive Overview**
- KPI cards: `Total Revenue`, `Total Profit`, `Profit Margin %`,
  `Total Orders`, `Avg Order Value`
- Line chart: `Total Revenue` by `dim_date[year_month]`
- Bar chart: `Total Revenue` by `dim_region[region]`
- Slicers: `dim_date[year]`, `dim_region[region]`, `dim_customer[segment]`

**Page 2 — Product Performance**
- Table or matrix: `dim_product[category]` / `dim_product[product_name]`
  × `Total Revenue`, `Total Profit`, `Total Units Sold`
- Bar chart: Top 10 products by `Total Revenue` (use `Is Top 10 Product`
  as a visual-level filter, or Top N filter on the visual)
- Scatter chart: `Total Revenue` vs `Profit Margin %` by product, sized by
  `Total Units Sold`, to spot high-revenue/low-margin products

**Page 3 — Customer Insights**
- Donut chart: `Total Revenue` by `dim_customer[segment]`
- Table: Top 10 customers by `Total Revenue`
- Card: `Active Customers`, `Revenue per Customer`

## 6. Interactive filtering
Add a slicer panel (Region, Segment, Category, Date range) on each page —
Power BI cross-filters visuals automatically. For a single global filter
panel, use **Sync Slicers** (View ribbon) across pages.

## 7. Publish (optional)
File → Publish → Publish to Power BI, if you have a Power BI account, to
get a shareable web link.

## Data refresh
If you re-run the Python pipeline (`scripts/01_data_cleaning.py` →
`02_load_to_sql.py`), just hit **Refresh** in Power BI Desktop's Home
ribbon to pull the updated numbers through automatically.
