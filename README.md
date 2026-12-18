# Sales & Dispatch Data Engineering Pipeline

A beginner-friendly, end-to-end portfolio project demonstrating how operational sales, truck movement and weighbridge data can be processed with **Python, Pandas and PostgreSQL**.

> **Portfolio simulation:** This project uses synthetic sample data and is inspired by common manufacturing/logistics workflows. It is not a system built or deployed at any employer. Do not upload confidential company data.

## Architecture

```text
CSV source files
   |
   v
Python + Pandas (extract, clean, validate, transform)
   |
   v
PostgreSQL staging tables
   |
   v
SQL analytics (joins, aggregations, KPIs)
   |
   v
Reports / Power BI (optional extension)
```

## Features

- Reads CSV files for customers, sales orders, truck movements and weighbridge readings.
- Validates required fields, timestamps and weight values.
- Removes duplicate source records.
- Calculates net weight, dispatch tonnes and truck turnaround time.
- Loads cleaned data into PostgreSQL staging tables.
- Includes SQL examples for customer sales, dispatch totals and truck turnaround.

## Repository structure

```text
sales-dispatch-data-engineering/
├── data/
│   ├── customers.csv
│   ├── sales_orders.csv
│   ├── truck_movements.csv
│   └── weighbridge.csv
├── sql/
│   ├── schema.sql
│   └── analytics.sql
├── src/
│   └── etl_pipeline.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Requirements

- Python 3.10+
- PostgreSQL 14+
- pgAdmin or `psql` (optional GUI/client)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/sales-dispatch-data-engineering.git
cd sales-dispatch-data-engineering
```

### 2. Create and activate a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

In pgAdmin or `psql`:

```sql
CREATE DATABASE sales_dispatch_db;
```

Connect to `sales_dispatch_db`, then execute `sql/schema.sql`.

### 5. Configure database credentials

Copy `.env.example` to `.env` and update the values for your local PostgreSQL setup.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sales_dispatch_db
DB_USER=postgres
DB_PASSWORD=your_local_password
```

Never commit `.env` or real passwords to GitHub.

### 6. Run the pipeline

From the repository root:

```bash
python src/etl_pipeline.py
```

The script loads the cleaned CSV data into the following staging tables:

- `stg_customers`
- `stg_sales_orders`
- `stg_truck_movements`
- `stg_weighbridge`

The script uses append-free replacement for this learning demo so rerunning it does not duplicate the same sample batch. In a production pipeline, use primary keys, batch IDs and proper upsert/incremental-load logic.

### 7. Run analytics

Execute `sql/analytics.sql` in pgAdmin Query Tool or `psql`.

## Business rules

- `net_weight_kg = gross_weight_kg - tare_weight_kg`
- `dispatch_tonnes = net_weight_kg / 1000`
- `truck_turnaround_minutes = out_time - in_time`
- Records with missing required IDs/timestamps or invalid negative weights are rejected from the cleaned dataset.
- An empty `out_time` means the truck has not yet exited; turnaround time remains NULL.

## Example interview explanation

"I created a simulated Sales and Dispatch ETL pipeline using Python, Pandas and PostgreSQL. The pipeline reads CSV files containing customer, order, truck movement and weighbridge data. Python validates and transforms the records, calculates net dispatch weight and truck turnaround time, and loads the processed data into PostgreSQL staging tables. I then use SQL joins, aggregations and window functions to produce operational KPIs."

Be transparent that this is a personal portfolio project using synthetic data.

## Future improvements

- Add automated tests with `pytest`.
- Add structured logging and a rejected-records report.
- Implement incremental loading with `ON CONFLICT`.
- Model a reporting warehouse with fact and dimension tables.
- Schedule the pipeline using Apache Airflow.
- Build a Power BI dashboard.
- Add Docker Compose for repeatable local setup.

## Skills demonstrated

Python, Pandas, ETL, data validation, PostgreSQL, SQL joins, aggregation, window functions, relational modelling and technical documentation.
