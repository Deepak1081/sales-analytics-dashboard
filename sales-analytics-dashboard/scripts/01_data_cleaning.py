"""
01_data_cleaning.py
--------------------
Cleans and preprocesses the raw sales export into an analysis-ready dataset.

Steps performed:
 1. Load raw CSV
 2. Drop exact duplicate rows
 3. Standardize text fields (trim whitespace, fix casing)
 4. Parse inconsistent date formats into a single datetime type
 5. Clean numeric fields (strip "$" from UnitPrice, coerce types)
 6. Handle missing values (CustomerName, Region, Discount)
 7. Remove invalid transactions (Quantity <= 0)
 8. Engineer KPI columns: Revenue, COGS, Profit, ProfitMargin
 9. Export cleaned dataset to CSV (used by SQL load step and Power BI)

Run:
    python 01_data_cleaning.py
Input:
    ../data/raw_sales_data.csv
Output:
    ../data/cleaned_sales_data.csv
"""

import pandas as pd
import numpy as np
import os

RAW_PATH = os.path.join("..", "data", "raw_sales_data.csv")
OUT_PATH = os.path.join("..", "data", "cleaned_sales_data.csv")


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"Loaded {len(df)} raw rows.")
    return df


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    print(f"Dropped {before - len(df)} exact duplicate rows.")
    return df


def clean_text_fields(df: pd.DataFrame) -> pd.DataFrame:
    df["Region"] = df["Region"].astype(str).str.strip().str.title()
    df["Region"] = df["Region"].replace({"Nan": np.nan, "": np.nan})
    df["CustomerName"] = df["CustomerName"].astype(str).str.strip()
    df["CustomerName"] = df["CustomerName"].replace({"": np.nan, "Nan": np.nan})
    df["Country"] = df["Country"].astype(str).str.strip().str.title()
    df["Category"] = df["Category"].astype(str).str.strip().str.title()
    df["ProductName"] = df["ProductName"].astype(str).str.strip().str.title()
    df["Segment"] = df["Segment"].astype(str).str.strip().str.title()
    df["SalesRep"] = df["SalesRep"].astype(str).str.strip()
    return df


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    def try_parse(val):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"):
            try:
                return pd.to_datetime(val, format=fmt)
            except (ValueError, TypeError):
                continue
        return pd.NaT

    df["OrderDate"] = df["OrderDate"].apply(try_parse)
    before = len(df)
    df = df.dropna(subset=["OrderDate"])
    print(f"Dropped {before - len(df)} rows with unparseable dates.")
    return df


def clean_numeric_fields(df: pd.DataFrame) -> pd.DataFrame:
    # Strip $ signs / stray characters from UnitPrice
    df["UnitPrice"] = (
        df["UnitPrice"].astype(str).str.replace("$", "", regex=False).str.strip()
    )
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    df["CostPrice"] = pd.to_numeric(df["CostPrice"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

    # Discount: missing -> 0, keep as fraction (0-1)
    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce").fillna(0)

    # Remove invalid transactions: non-positive quantity or missing price
    before = len(df)
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"].notna())]
    print(f"Dropped {before - len(df)} rows with invalid Quantity/UnitPrice.")
    return df


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    df["CustomerName"] = df["CustomerName"].fillna("Unknown Customer")
    df["Region"] = df["Region"].fillna("Unspecified")
    return df


def engineer_kpis(df: pd.DataFrame) -> pd.DataFrame:
    df["GrossRevenue"] = df["Quantity"] * df["UnitPrice"]
    df["Revenue"] = df["GrossRevenue"] * (1 - df["Discount"])
    df["COGS"] = df["Quantity"] * df["CostPrice"]
    df["Profit"] = df["Revenue"] - df["COGS"]
    df["ProfitMargin"] = np.where(df["Revenue"] > 0, df["Profit"] / df["Revenue"], 0)
    df["OrderYear"] = df["OrderDate"].dt.year
    df["OrderMonth"] = df["OrderDate"].dt.month
    df["OrderYearMonth"] = df["OrderDate"].dt.to_period("M").astype(str)
    return df


def main():
    df = load_data(RAW_PATH)
    df = drop_duplicates(df)
    df = clean_text_fields(df)
    df = parse_dates(df)
    df = clean_numeric_fields(df)
    df = handle_missing_values(df)
    df = engineer_kpis(df)

    cols = [
        "OrderID", "OrderDate", "OrderYear", "OrderMonth", "OrderYearMonth",
        "CustomerID", "CustomerName", "Segment",
        "Region", "Country",
        "ProductID", "ProductName", "Category",
        "Quantity", "UnitPrice", "Discount", "CostPrice",
        "GrossRevenue", "Revenue", "COGS", "Profit", "ProfitMargin",
        "SalesRep",
    ]
    df = df[cols].sort_values("OrderDate").reset_index(drop=True)

    df.to_csv(OUT_PATH, index=False)
    print(f"\nSaved cleaned dataset -> {OUT_PATH}")
    print(f"Final row count: {len(df)}")
    print("\n--- Quick KPI sanity check ---")
    print(f"Total Revenue: ${df['Revenue'].sum():,.2f}")
    print(f"Total Profit:  ${df['Profit'].sum():,.2f}")
    print(f"Avg Profit Margin: {df['ProfitMargin'].mean()*100:.1f}%")


if __name__ == "__main__":
    main()
