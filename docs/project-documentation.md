# Project Documentation

## Architecture

```
Browser ── HTML (Jinja2) + CSS + small JS ──┐
                                            ▼
                        Flask routes (app/routes)      request parsing, role checks, flash messages
                                            ▼
                        Models (app/models)            all SQL, transactions, error translation
                                            ▼
                        MySQL (database/schema.sql)    constraints, trigger, indexes
```

- `app/db.py`: one connection per request, query helpers, `transaction()` context manager, translation of MySQL integrity errors into user-readable messages.
- `app/validation.py`: input parsing shared by all routes.
- `app/routes/auth.py`: session login, `login_required` and `roles_required` decorators, navigation per role.
- CSRF: every POST must carry the session token (`csrf_field()` in templates, checked in `app/__init__.py`).
- All queries use parameter placeholders; no SQL is built from user input except the generated `IN (%s, ...)` placeholder list.

## Roles and permissions

| Area | Admin | Cashier | Manager |
|---|---|---|---|
| Dashboard, orders, payments (view) | ✓ | ✓ | ✓ |
| Create/edit orders, record payments | ✓ | ✓ | – |
| Delete orders (unpaid only) | ✓ | – | – |
| Customers: view | ✓ | ✓ | ✓ |
| Customers: add/update | ✓ | ✓ | – |
| Customers: delete | ✓ | – | – |
| Menu: view | ✓ | ✓ | ✓ |
| Menu items and categories: manage | ✓ | – | – |
| Employees: manage | ✓ | – | – |
| Daily and sales reports | ✓ | – | ✓ |

## Requirement traceability

| PPT requirement | Implemented in | Status |
|---|---|---|
| Customer records: add, update, delete (slide 9) | `routes/customers.py`, `models/customers.py`, `templates/customers/` | Complete |
| Employee records (slides 2, 8) | `routes/employees.py`, `models/employees.py`, `templates/employees/` | Complete |
| Menu items: add, update (slide 9) | `routes/menu.py`, `models/menu.py`, `templates/menu/` | Complete |
| Category management (slide 5) | `routes/menu.py` (`/categories`), `models/menu.py` | Complete |
| Create and manage orders (slide 9) | `routes/orders.py`, `models/orders.py`, `templates/orders/`, `static/js/order_form.js` | Complete |
| Multiple items in one order (slide 9) | `order_item` table, order form with dynamic lines | Complete |
| Calculate order totals (slide 9) | `models/orders.py::_recalculate_total`, JS live total | Complete |
| Record payment details, split payments (slides 9, 15) | `models/payments.py::record`, order detail page | Complete |
| Retrieve previous orders (slide 9) | Orders list filters (customer, date, status, search) | Complete |
| Daily sales report (slide 9) | `routes/reports.py::daily`, `models/reports.py` | Complete |
| Basic sales reports (slide 5) | `routes/reports.py::sales` | Complete |
| Admin / Cashier / Manager roles (slide 8) | `routes/auth.py`, `roles_required` on every route | Complete |
| Seven entities and attributes (slides 11, 12) | `database/schema.sql` | Complete (plus Username, PasswordHash on employee) |
| PK/FK and cardinalities (slides 13, 15) | `database/schema.sql` | Complete |
| Business rules (slide 10) | Constraints, trigger and transactions (see database-design.md) | Complete |
| 3NF and junction table (slides 14, 17) | `database/schema.sql`, `docs/database-design.md` | Complete |
| MySQL and SQL (slide 6) | `database/*.sql`, PyMySQL with parameterized queries | Complete |
| ERD in Draw.io (slide 6) | Not part of the application | Not included; the ER summary is in database-design.md |

## Testing performed

Run against a real MySQL 8.0 server:

- Schema and seed scripts load without errors; seed data passes an integrity audit (totals equal the sum of lines, every order has items, no order is overpaid).
- Database constraints tested by direct SQL: foreign keys (insert and delete), CHECK constraints, UNIQUE constraints, NOT NULL, the last-line trigger, and cascade delete of order lines.
- Application tested through Flask's test client with the three demo accounts: login, logout, role restrictions, every page, create/update/delete flows, validation errors, duplicate and missing records, partial and split payments, overpayment rejection, editing and deleting orders, and the database-unavailable page.

Not tested: the order form's JavaScript (dynamic rows, live total) was only syntax-checked, not run in a browser; layout was not visually reviewed on real screens; no concurrent-user or load testing.
