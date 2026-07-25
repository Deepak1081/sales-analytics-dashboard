"""
03_build_excel_workbook.py
---------------------------
Builds Sales_Analytics_Workbook.xlsx:
  - "Sales Data" sheet: full cleaned dataset as an Excel Table
  - "Dashboard Summary" sheet: KPI cards + breakdown tables driven entirely
    by live formulas (SUMIFS/COUNTIFS/AVERAGEIFS) referencing "Sales Data",
    so the workbook recalculates if the data changes.

Run:
    python 03_build_excel_workbook.py
Output:
    ../excel/Sales_Analytics_Workbook.xlsx
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import os

CSV_PATH = os.path.join("..", "data", "cleaned_sales_data.csv")
OUT_PATH = os.path.join("..", "excel", "Sales_Analytics_Workbook.xlsx")

FONT_NAME = "Arial"
HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
HEADER_FONT = Font(name=FONT_NAME, bold=True, color="FFFFFF")
TITLE_FONT = Font(name=FONT_NAME, bold=True, size=14)
LABEL_FONT = Font(name=FONT_NAME, bold=True)
BODY_FONT = Font(name=FONT_NAME)


def build_data_sheet(wb, df: pd.DataFrame):
    ws = wb.active
    ws.title = "Sales Data"

    headers = list(df.columns)
    ws.append(headers)
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center")

    for row in df.itertuples(index=False):
        ws.append(list(row))

    n_rows = len(df) + 1
    n_cols = len(headers)
    last_col_letter = get_column_letter(n_cols)

    table_ref = f"A1:{last_col_letter}{n_rows}"
    table = Table(displayName="SalesData", ref=table_ref)
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium9", showRowStripes=True
    )
    ws.add_table(table)

    # Reasonable column widths
    widths = {
        "OrderDate": 12, "OrderYearMonth": 14, "CustomerName": 20, "Segment": 13,
        "Region": 12, "Country": 12, "ProductName": 20, "Category": 16,
        "Revenue": 12, "Profit": 12, "ProfitMargin": 13, "SalesRep": 14,
    }
    for i, h in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 11)

    for row in ws.iter_rows(min_row=2, max_row=n_rows):
        for cell in row:
            cell.font = BODY_FONT

    return ws, n_rows, headers


def col_letter(headers, name):
    return get_column_letter(headers.index(name) + 1)


def build_summary_sheet(wb, headers, n_rows):
    ws = wb.create_sheet("Dashboard Summary")
    data_ref = lambda col: f"'Sales Data'!${col_letter(headers, col)}$2:${col_letter(headers, col)}${n_rows}"

    ws["A1"] = "Sales Analytics — Executive Summary"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:D1")

    # --- KPI cards ---
    kpis = [
        ("Total Revenue", f"=SUM({data_ref('Revenue')})", '"$"#,##0'),
        ("Total Profit", f"=SUM({data_ref('Profit')})", '"$"#,##0'),
        ("Total Orders", f"=COUNTA({data_ref('OrderID')})", '#,##0'),
        ("Avg Order Value", f"=SUM({data_ref('Revenue')})/COUNTA({data_ref('OrderID')})", '"$"#,##0.00'),
        ("Overall Profit Margin", f"=SUM({data_ref('Profit')})/SUM({data_ref('Revenue')})", "0.0%"),
    ]
    r = 3
    ws[f"A{r}"] = "Key Performance Indicators"
    ws[f"A{r}"].font = LABEL_FONT
    r += 1
    for label, formula, fmt in kpis:
        ws[f"A{r}"] = label
        ws[f"A{r}"].font = BODY_FONT
        ws[f"B{r}"] = formula
        ws[f"B{r}"].font = Font(name=FONT_NAME, bold=True)
        ws[f"B{r}"].number_format = fmt
        r += 1

    # --- Revenue & Profit by Region ---
    r += 1
    ws[f"A{r}"] = "Revenue & Profit by Region"
    ws[f"A{r}"].font = LABEL_FONT
    r += 1
    header_row = r
    ws[f"A{r}"] = "Region"
    ws[f"B{r}"] = "Revenue"
    ws[f"C{r}"] = "Profit"
    for c in ["A", "B", "C"]:
        ws[f"{c}{r}"].font = HEADER_FONT
        ws[f"{c}{r}"].fill = HEADER_FILL
    r += 1
    regions = ["North", "South", "East", "West", "Central", "Unspecified"]
    region_start = r
    for region in regions:
        ws[f"A{r}"] = region
        ws[f"B{r}"] = f"=SUMIFS({data_ref('Revenue')},{data_ref('Region')},A{r})"
        ws[f"C{r}"] = f"=SUMIFS({data_ref('Profit')},{data_ref('Region')},A{r})"
        ws[f"B{r}"].number_format = '"$"#,##0'
        ws[f"C{r}"].number_format = '"$"#,##0'
        r += 1

    # --- Revenue by Category ---
    r += 1
    ws[f"A{r}"] = "Revenue & Profit by Category"
    ws[f"A{r}"].font = LABEL_FONT
    r += 1
    ws[f"A{r}"] = "Category"
    ws[f"B{r}"] = "Revenue"
    ws[f"C{r}"] = "Profit"
    for c in ["A", "B", "C"]:
        ws[f"{c}{r}"].font = HEADER_FONT
        ws[f"{c}{r}"].fill = HEADER_FILL
    r += 1
    categories = ["Electronics", "Furniture", "Stationery", "Apparel", "Home Appliances"]
    for cat in categories:
        ws[f"A{r}"] = cat
        ws[f"B{r}"] = f"=SUMIFS({data_ref('Revenue')},{data_ref('Category')},A{r})"
        ws[f"C{r}"] = f"=SUMIFS({data_ref('Profit')},{data_ref('Category')},A{r})"
        ws[f"B{r}"].number_format = '"$"#,##0'
        ws[f"C{r}"].number_format = '"$"#,##0'
        r += 1

    # --- Revenue by Segment ---
    r += 1
    ws[f"A{r}"] = "Revenue by Customer Segment"
    ws[f"A{r}"].font = LABEL_FONT
    r += 1
    ws[f"A{r}"] = "Segment"
    ws[f"B{r}"] = "Revenue"
    ws[f"C{r}"] = "Orders"
    for c in ["A", "B", "C"]:
        ws[f"{c}{r}"].font = HEADER_FONT
        ws[f"{c}{r}"].fill = HEADER_FILL
    r += 1
    segments = ["Consumer", "Corporate", "Home Office"]
    for seg in segments:
        ws[f"A{r}"] = seg
        ws[f"B{r}"] = f"=SUMIFS({data_ref('Revenue')},{data_ref('Segment')},A{r})"
        ws[f"C{r}"] = f"=COUNTIFS({data_ref('Segment')},A{r})"
        ws[f"B{r}"].number_format = '"$"#,##0'
        r += 1

    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 16

    for row in ws.iter_rows(min_row=1, max_row=r):
        for cell in row:
            if cell.font is None or cell.font.name != FONT_NAME:
                if not cell.font or (cell.font.name in (None, "Calibri")):
                    cell.font = Font(name=FONT_NAME, bold=cell.font.bold if cell.font else False)


def main():
    df = pd.read_csv(CSV_PATH)
    wb = Workbook()
    ws_data, n_rows, headers = build_data_sheet(wb, df)
    build_summary_sheet(wb, headers, n_rows)
    wb.active = 1  # show Dashboard Summary first when opened

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    wb.save(OUT_PATH)
    print(f"Saved workbook -> {OUT_PATH}")


if __name__ == "__main__":
    main()
