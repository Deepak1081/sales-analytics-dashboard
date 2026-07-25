"""
02_load_to_sql.py
------------------
Loads the cleaned sales dataset into a SQLite database (sales_analytics.db)
using the star schema defined in ../sql/schema.sql. SQLite is used here so
the whole project runs anywhere with zero setup; the same schema.sql works
on MySQL/PostgreSQL with trivial syntax tweaks (see comments in that file).

Run:
    python 02_load_to_sql.py
Input:
    ../data/cleaned_sales_data.csv
    ../sql/schema.sql
Output:
    ../data/sales_analytics.db
"""

import sqlite3
import pandas as pd
import os

CSV_PATH = os.path.join("..", "data", "cleaned_sales_data.csv")
SCHEMA_PATH = os.path.join("..", "sql", "schema.sql")
DB_PATH = os.path.join("..", "data", "sales_analytics.db")


def build_schema(conn):
    with open(SCHEMA_PATH, "r") as f:
        conn.executescript(f.read())


def load_dimensions_and_fact(conn, df: pd.DataFrame):
    # --- dim_customer ---
    dim_customer = (
        df[["CustomerID", "CustomerName", "Segment"]]
        .drop_duplicates(subset="CustomerID")
        .rename(columns={"CustomerID": "customer_id", "CustomerName": "customer_name", "Segment": "segment"})
    )
    dim_customer.to_sql("dim_customer", conn, if_exists="append", index=False)

    # --- dim_product ---
    dim_product = (
        df[["ProductID", "ProductName", "Category"]]
        .drop_duplicates(subset="ProductID")
        .rename(columns={"ProductID": "product_id", "ProductName": "product_name", "Category": "category"})
    )
    dim_product.to_sql("dim_product", conn, if_exists="append", index=False)

    # --- dim_region ---
    dim_region_src = df[["Region", "Country"]].drop_duplicates().reset_index(drop=True)
    dim_region_src.insert(0, "region_id", range(1, len(dim_region_src) + 1))
    dim_region_src = dim_region_src.rename(columns={"Region": "region", "Country": "country"})
    dim_region_src.to_sql("dim_region", conn, if_exists="append", index=False)

    # map (region, country) -> region_id for the fact table
    region_map = {
        (row.region, row.country): row.region_id for row in dim_region_src.itertuples()
    }

    # --- dim_date ---
    dim_date = df[["OrderDate"]].drop_duplicates().copy()
    dim_date["OrderDate"] = pd.to_datetime(dim_date["OrderDate"])
    dim_date["date_id"] = dim_date["OrderDate"].dt.strftime("%Y-%m-%d")
    dim_date["full_date"] = dim_date["date_id"]
    dim_date["year"] = dim_date["OrderDate"].dt.year
    dim_date["month"] = dim_date["OrderDate"].dt.month
    dim_date["month_name"] = dim_date["OrderDate"].dt.strftime("%B")
    dim_date["quarter"] = dim_date["OrderDate"].dt.quarter
    dim_date["year_month"] = dim_date["OrderDate"].dt.strftime("%Y-%m")
    dim_date = dim_date[["date_id", "full_date", "year", "month", "month_name", "quarter", "year_month"]]
    dim_date.to_sql("dim_date", conn, if_exists="append", index=False)

    # --- fact_sales ---
    fact = df.copy()
    fact["date_id"] = pd.to_datetime(fact["OrderDate"]).dt.strftime("%Y-%m-%d")
    fact["region_id"] = fact.apply(lambda r: region_map[(r["Region"], r["Country"])], axis=1)

    fact = fact.rename(columns={
        "OrderID": "order_id",
        "CustomerID": "customer_id",
        "ProductID": "product_id",
        "SalesRep": "sales_rep",
        "Quantity": "quantity",
        "UnitPrice": "unit_price",
        "Discount": "discount",
        "CostPrice": "cost_price",
        "GrossRevenue": "gross_revenue",
        "Revenue": "revenue",
        "COGS": "cogs",
        "Profit": "profit",
        "ProfitMargin": "profit_margin",
    })

    fact_cols = [
        "order_id", "date_id", "customer_id", "product_id", "region_id", "sales_rep",
        "quantity", "unit_price", "discount", "cost_price",
        "gross_revenue", "revenue", "cogs", "profit", "profit_margin",
    ]
    fact[fact_cols].to_sql("fact_sales", conn, if_exists="append", index=False)


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    df = pd.read_csv(CSV_PATH)
    conn = sqlite3.connect(DB_PATH)
    try:
        build_schema(conn)
        load_dimensions_and_fact(conn, df)
        conn.commit()

        counts = {}
        for table in ["dim_customer", "dim_product", "dim_region", "dim_date", "fact_sales"]:
            counts[table] = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

        print(f"Loaded database -> {DB_PATH}")
        for t, c in counts.items():
            print(f"  {t}: {c} rows")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
