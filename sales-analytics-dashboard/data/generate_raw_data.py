"""
generate_raw_data.py
---------------------
Generates a synthetic, intentionally messy raw sales transactions dataset
(raw_sales_data.csv) that mimics a real-world export from an ERP/CRM system.

Messiness injected on purpose so the cleaning script has real work to do:
 - Duplicate rows
 - Missing values (CustomerName, Discount, Region)
 - Inconsistent text casing / whitespace ("north", " North ", "NORTH")
 - Mixed date formats
 - A few negative / zero quantities (data entry errors)
 - A few unit prices stored as strings with currency symbols

Run:
    python generate_raw_data.py
Produces:
    raw_sales_data.csv  (~5,000 rows)
"""

import random
import csv
from datetime import datetime, timedelta

random.seed(42)

N_ROWS = 5000

REGIONS = ["North", "South", "East", "West", "Central"]
COUNTRIES = {
    "North": ["USA", "Canada"],
    "South": ["India", "Brazil"],
    "East": ["China", "Japan", "India"],
    "West": ["USA", "UK"],
    "Central": ["Germany", "France"],
}
CATEGORIES = {
    "Electronics": ["Wireless Mouse", "Bluetooth Speaker", "4K Monitor", "Laptop Stand", "USB-C Hub"],
    "Furniture": ["Office Chair", "Standing Desk", "Bookshelf", "Filing Cabinet"],
    "Stationery": ["Notebook Pack", "Gel Pens", "Whiteboard", "Sticky Notes"],
    "Apparel": ["Company T-Shirt", "Hoodie", "Cap"],
    "Home Appliances": ["Air Purifier", "Electric Kettle", "Desk Lamp"],
}
SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SALES_REPS = ["A. Sharma", "J. Lee", "M. Ortiz", "P. Singh", "R. Chen", "S. Khan", "T. Brooks"]

FIRST_NAMES = ["Aarav", "John", "Mia", "Wei", "Fatima", "Liam", "Sara", "Carlos", "Yuki", "Elena",
               "Noah", "Priya", "David", "Anna", "Omar", "Grace", "Ivan", "Mei", "Lucas", "Nina"]
LAST_NAMES = ["Sharma", "Smith", "Wang", "Khan", "Garcia", "Brown", "Patel", "Muller", "Tanaka",
              "Ivanov", "Johnson", "Kim", "Rossi", "Nguyen", "Silva", "Kumar", "Fischer", "Chen"]

date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"]

def random_date():
    start = datetime(2022, 1, 1)
    end = datetime(2024, 12, 31)
    delta = end - start
    d = start + timedelta(days=random.randint(0, delta.days))
    fmt = random.choice(date_formats)
    return d.strftime(fmt)

def messy_region(region):
    variant = random.random()
    if variant < 0.15:
        return region.upper()
    elif variant < 0.30:
        return f" {region.lower()} "
    elif variant < 0.35:
        return None  # missing
    return region

rows = []
customer_pool = [(cid, f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}") for cid in range(1000, 1300)]

for i in range(1, N_ROWS + 1):
    order_id = 100000 + i
    cust_id, cust_name = random.choice(customer_pool)
    region = random.choice(REGIONS)
    country = random.choice(COUNTRIES[region])
    category = random.choice(list(CATEGORIES.keys()))
    product = random.choice(CATEGORIES[category])
    product_id = f"P-{abs(hash(product)) % 1000:03d}"
    quantity = random.choice([1, 1, 2, 2, 3, 4, 5, -1, 0])  # a couple of bad entries
    base_price = round(random.uniform(8, 450), 2)
    unit_price = f"${base_price}" if random.random() < 0.1 else base_price  # some as strings
    discount = "" if random.random() < 0.2 else round(random.choice([0, 0, 0.05, 0.1, 0.15, 0.2]), 2)
    cost_price = round(base_price * random.uniform(0.5, 0.8), 2)
    segment = random.choice(SEGMENTS)
    rep = random.choice(SALES_REPS)

    rows.append({
        "OrderID": order_id,
        "OrderDate": random_date(),
        "CustomerID": cust_id,
        "CustomerName": cust_name if random.random() > 0.03 else "",
        "Region": messy_region(region),
        "Country": country,
        "ProductID": product_id,
        "ProductName": product,
        "Category": category,
        "Quantity": quantity,
        "UnitPrice": unit_price,
        "Discount": discount,
        "CostPrice": cost_price,
        "Segment": segment,
        "SalesRep": rep,
    })

# Inject ~2% exact duplicate rows
dupes = random.sample(rows, k=int(N_ROWS * 0.02))
rows.extend(dupes)
random.shuffle(rows)

fieldnames = list(rows[0].keys())
with open("raw_sales_data.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated raw_sales_data.csv with {len(rows)} rows (including duplicates/messiness).")
