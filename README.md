# Cafe Management System

CSC270 Database Systems project: a web application for the daily operations of a cafe, built on the relational design from the project presentation (7 tables: customer, employee, category, menu_item, orders, order_item, payment).

## Features

- Role-based login for Admin, Cashier and Manager
- Customer, employee, category and menu management
- Orders with several items, live total, edit and delete while unpaid
- Payments with split payments and balance tracking (Unpaid / Partial / Paid)
- Order and payment history with filters
- Daily sales report and sales analysis (by day, category, employee, top items)

## Technologies

Python 3.10+, Flask, PyMySQL, MySQL 8.0, Jinja2 templates, plain CSS and JavaScript.

## Prerequisites

- Python 3.10 or newer
- MySQL Server 8.0.16 or newer (CHECK constraints are only enforced from 8.0.16)

## Setup

1. **Create the database** (this drops and recreates `cafe_management`):

   ```
   mysql -u root -p < database/schema.sql
   mysql -u root -p < database/seed.sql
   ```

   In MySQL Workbench you can instead open and run `schema.sql`, then `seed.sql`.

2. **Install dependencies**

   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)
   source venv/bin/activate       (macOS / Linux)
   pip install -r requirements.txt
   ```

3. **Configure** by copying `.env.example` to `.env` and filling in your MySQL password and a random `SECRET_KEY`.

4. **Run**

   ```
   python run.py
   ```

   Open http://127.0.0.1:5000

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Manager | `manager` | `manager123` |
| Cashier | `cashier1` | `cashier123` |

Change these passwords from the Employees page before using the system for anything real.

## Project structure

```
app/
  __init__.py        app factory, CSRF check, template filters, error pages
  config.py, db.py   settings, connection and transaction helpers
  validation.py      input parsing
  models/            all SQL, one module per area
  routes/            one blueprint per area
  templates/, static/
database/
  schema.sql         tables, constraints, indexes, trigger
  seed.sql           demo data (dates are relative to the day you load it)
  queries.sql        the main SQL queries, for demonstration in Workbench
docs/
  requirements-analysis.md, database-design.md, project-documentation.md
run.py
```

## Notes

- Orders are created under the logged-in employee. Customers are optional in practice: use the preloaded "Walk-in Customer" (ID 1).
- An order that has payments cannot be edited or deleted; the order's customer, items and payments therefore stay consistent.
- See `docs/` for the requirement analysis, design decisions, permissions table and traceability to the presentation.
