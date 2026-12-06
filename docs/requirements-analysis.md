# Requirements Analysis

Source of truth: `Cafe_Management_System_CSC270_Presentation.pptx` (18 slides). Items are classified as **explicit** (stated on a slide), **implied** (needed to make an explicit item work) or **optional**.

## 1. Explicit requirements

| # | Requirement | Slide |
|---|---|---|
| E1 | Maintain customer and employee records | 2, 9 |
| E2 | Manage food/beverage menu and categories | 2, 5 |
| E3 | Record orders and order items; several items per order | 2, 9 |
| E4 | Calculate order totals / bills | 2, 9 |
| E5 | Store payment details (an order may have several payments) | 2, 9, 15 |
| E6 | Retrieve previous orders / historical data | 2, 9 |
| E7 | Daily sales report; basic sales reports | 2, 5, 9 |
| E8 | Customers: add, update, delete | 9 |
| E9 | Menu items: add, update | 9 |
| E10 | Users: Admin (employees, menu, system records), Cashier (orders, items, payments), Manager (sales, reports, activity) | 8 |
| E11 | Seven entities with the exact attributes of slide 12 | 11, 12 |
| E12 | PK/FK layout of slide 13 and cardinalities of slide 15 | 13, 15 |
| E13 | Business rules: unique IDs; order has one customer and one employee; order has at least one item; item belongs to one category; payment references a valid order; quantity > 0 | 10 |
| E14 | 3NF design, OrderItem as junction table | 14, 17 |
| E15 | MySQL as DBMS, SQL for all operations | 6 |
| E16 | Out of scope: delivery integration, online payment gateway, inventory forecasting, multi-branch | 5 |

## 2. Implied requirements

| # | Requirement | Reason |
|---|---|---|
| I1 | Login with role-based access | Slide 8 defines three roles with different permissions |
| I2 | `Username` and `PasswordHash` columns on EMPLOYEE | Roles need credentials; the slides list no user table, so two columns were added to the existing entity instead of an eighth table |
| I3 | A default "Walk-in Customer" record | Every order needs a customer (rule 2), but cafe customers are often anonymous |
| I4 | `UnitPrice` stored per order line | Given on slide 12; keeps historic bills correct when menu prices change |
| I5 | Payment status (Unpaid / Partial / Paid) derived from payments vs. total | Slide 15 allows split payments, so the cashier needs a balance |
| I6 | Payment amount must not exceed the remaining balance | Prevents inconsistent financial data |
| I7 | Order edit/delete only while it has no payments | No order status column exists in the design; this protects recorded payments |
| I8 | Category management (add, rename, delete when empty) | "Menu and category management" is in scope on slide 5 |

## 3. Ambiguities and the decision taken

| Ambiguity | Decision |
|---|---|
| Slide 13's key table omits EMPLOYEE and CATEGORY | Both have an ID primary key, as slides 12 and 16 show |
| Allowed values of `Role` and `PaymentMethod` are not listed | Role: Admin, Cashier, Manager (slide 8). PaymentMethod: Cash, Card, Mobile Wallet; online gateway integration is out of scope |
| Who may delete customers | Admin only; Cashier may add/update because orders require customers |
| "Create and manage orders" | Create, view, edit lines/customer (until paid), delete (Admin, until paid) |
| Menu item deletion | Not requested (slide 9 says add and update), so not offered |
| `TotalAmount` is derived data stored in ORDERS | Kept because slide 12 lists it; maintained inside the same transaction that changes order lines |
| Duplicate menu item on one order | One line per item (`UNIQUE (OrderID, ItemID)`); repeated selections are merged by quantity |
| Salary visibility | Only Admin can see Employees, so salaries are Admin-only |
| Currency | Rs (Pakistani rupee), configurable in `app/config.py` |

## 4. Optional improvements (kept minimal)

Order, payment and customer search filters; sales analysis (by day, category, employee, top items); CSRF protection on every POST. No other features were added.
