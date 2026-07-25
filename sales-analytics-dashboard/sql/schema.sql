-- =========================================================
-- schema.sql
-- Star-schema data warehouse for the Sales Analytics Dashboard
-- Compatible with SQLite / MySQL / PostgreSQL (minor type tweaks may be
-- needed for MySQL/Postgres, e.g. AUTOINCREMENT -> AUTO_INCREMENT / SERIAL)
-- =========================================================

DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_date;

-- ---------------------------------------------------------
-- Dimension: Customer
-- ---------------------------------------------------------
CREATE TABLE dim_customer (
    customer_id     INTEGER PRIMARY KEY,
    customer_name   TEXT NOT NULL,
    segment         TEXT
);

-- ---------------------------------------------------------
-- Dimension: Product
-- ---------------------------------------------------------
CREATE TABLE dim_product (
    product_id      TEXT PRIMARY KEY,
    product_name    TEXT NOT NULL,
    category        TEXT
);

-- ---------------------------------------------------------
-- Dimension: Region
-- ---------------------------------------------------------
CREATE TABLE dim_region (
    region_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    region          TEXT NOT NULL,
    country         TEXT NOT NULL,
    UNIQUE(region, country)
);

-- ---------------------------------------------------------
-- Dimension: Date
-- ---------------------------------------------------------
CREATE TABLE dim_date (
    date_id         TEXT PRIMARY KEY,   -- YYYY-MM-DD
    full_date       DATE NOT NULL,
    year            INTEGER NOT NULL,
    month           INTEGER NOT NULL,
    month_name      TEXT NOT NULL,
    quarter         INTEGER NOT NULL,
    year_month      TEXT NOT NULL       -- YYYY-MM
);

-- ---------------------------------------------------------
-- Fact: Sales (one row per order line)
-- ---------------------------------------------------------
CREATE TABLE fact_sales (
    order_id        INTEGER PRIMARY KEY,
    date_id         TEXT NOT NULL REFERENCES dim_date(date_id),
    customer_id     INTEGER NOT NULL REFERENCES dim_customer(customer_id),
    product_id      TEXT NOT NULL REFERENCES dim_product(product_id),
    region_id       INTEGER NOT NULL REFERENCES dim_region(region_id),
    sales_rep       TEXT,
    quantity        INTEGER NOT NULL,
    unit_price      REAL NOT NULL,
    discount        REAL NOT NULL DEFAULT 0,
    cost_price      REAL NOT NULL,
    gross_revenue   REAL NOT NULL,
    revenue         REAL NOT NULL,
    cogs            REAL NOT NULL,
    profit          REAL NOT NULL,
    profit_margin   REAL NOT NULL
);

CREATE INDEX idx_fact_sales_date ON fact_sales(date_id);
CREATE INDEX idx_fact_sales_customer ON fact_sales(customer_id);
CREATE INDEX idx_fact_sales_product ON fact_sales(product_id);
CREATE INDEX idx_fact_sales_region ON fact_sales(region_id);
