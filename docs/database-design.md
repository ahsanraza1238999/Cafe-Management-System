# Database Design

DBMS: MySQL 8.0 (InnoDB). Full DDL: `database/schema.sql`. Demo queries: `database/queries.sql`.

## ER summary

```
CATEGORY 1──M MENU_ITEM 1──M ORDER_ITEM M──1 ORDERS M──1 CUSTOMER
                                              │  └──M──1 EMPLOYEE
                                              1
                                              │
                                              M
                                           PAYMENT
```

ORDER_ITEM is the associative entity that resolves the many-to-many relationship between ORDERS and MENU_ITEM.

## Tables

| Table | Columns | Keys and constraints |
|---|---|---|
| customer | CustomerID, Name, Phone | PK CustomerID; Phone UNIQUE (nullable); Name not blank |
| employee | EmployeeID, Name, Role, Salary, Username, PasswordHash | PK EmployeeID; Username UNIQUE; Role IN (Admin, Cashier, Manager); Salary >= 0 |
| category | CategoryID, CategoryName | PK CategoryID; CategoryName UNIQUE |
| menu_item | ItemID, ItemName, Price, CategoryID | PK ItemID; FK CategoryID → category (RESTRICT); ItemName UNIQUE; Price > 0 |
| orders | OrderID, CustomerID, EmployeeID, OrderDate, TotalAmount | PK OrderID; FK CustomerID → customer, FK EmployeeID → employee (RESTRICT); TotalAmount >= 0; OrderDate defaults to now; indexes on date, customer, employee |
| order_item | OrderItemID, OrderID, ItemID, Quantity, UnitPrice | PK OrderItemID; FK OrderID → orders (CASCADE), FK ItemID → menu_item (RESTRICT); UNIQUE (OrderID, ItemID); Quantity > 0; UnitPrice > 0 |
| payment | PaymentID, OrderID, PaymentDate, Amount, PaymentMethod | PK PaymentID; FK OrderID → orders (RESTRICT); Amount > 0; PaymentMethod IN (Cash, Card, Mobile Wallet); indexes on order and date |

The attribute lists match slide 12 exactly, except `Username` and `PasswordHash` on employee (see requirements analysis, I2).

## Business rules and where they are enforced

| Rule (slide 10) | Enforcement |
|---|---|
| Unique IDs | Auto-increment primary keys |
| Order has one customer and one employee | `NOT NULL` foreign keys on orders |
| Order has at least one item | Application transaction rejects empty orders; trigger `trg_order_item_keep_last_line` blocks deleting the last line of an order |
| Item belongs to one category | `NOT NULL` FK on menu_item |
| Payment references a valid order | FK on payment |
| Quantity > 0 | `CHECK (Quantity > 0)` |

Additional rule enforced in the application: total payments for an order cannot exceed its total (checked under a row lock, `SELECT ... FOR UPDATE`).

## Normalization

- **1NF**: every column is atomic; items of an order are rows of `order_item`, not a list in one cell.
- **2NF**: `order_item` has a single-column surrogate key, and customer data lives only in `customer`, so nothing depends on part of a composite key.
- **3NF**: category name is stored in `category`, customer name/phone in `customer`, and employee data in `employee`; no non-key column depends on another non-key column.
- **Deliberate exceptions** (both are on the slides): `orders.TotalAmount` is a stored aggregate, kept consistent by recalculating it in the transaction that changes the lines; `order_item.UnitPrice` is a price snapshot, not a copy of `menu_item.Price`, so old bills do not change when the menu does.

## Transactions

| Operation | Why a transaction |
|---|---|
| Create order | Order row, all lines and the total are written together or not at all |
| Edit order | Lines are updated/inserted/deleted and the total recalculated atomically, under a lock on the order |
| Record payment | The order row is locked while the balance is checked, so two cashiers cannot overpay |
