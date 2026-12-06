from pymysql.err import IntegrityError

from app import db

PAYMENT_STATUS_SQL = """
    CASE WHEN COALESCE(p.Paid, 0) = 0 THEN 'Unpaid'
         WHEN p.Paid < o.TotalAmount THEN 'Partial'
         ELSE 'Paid' END
"""

ORDER_SUMMARY_SQL = f"""
    SELECT o.OrderID, o.OrderDate, o.TotalAmount, o.CustomerID, c.Name AS CustomerName,
           o.EmployeeID, e.Name AS EmployeeName,
           COALESCE(p.Paid, 0) AS Paid, o.TotalAmount - COALESCE(p.Paid, 0) AS Balance,
           {PAYMENT_STATUS_SQL} AS PaymentStatus
    FROM orders o
    JOIN customer c ON c.CustomerID = o.CustomerID
    JOIN employee e ON e.EmployeeID = o.EmployeeID
    LEFT JOIN (SELECT OrderID, SUM(Amount) AS Paid FROM payment GROUP BY OrderID) p ON p.OrderID = o.OrderID
"""

LIST_LIMIT = 300


def search(term="", customer_id=None, date_from=None, date_to=None, status=""):
    conditions, params = [], []
    if term:
        conditions.append("(c.Name LIKE %s OR o.OrderID = %s)")
        params += [f"%{term}%", int(term) if term.isdigit() else 0]
    if customer_id:
        conditions.append("o.CustomerID = %s")
        params.append(customer_id)
    if date_from:
        conditions.append("o.OrderDate >= %s")
        params.append(date_from)
    if date_to:
        conditions.append("o.OrderDate < %s + INTERVAL 1 DAY")
        params.append(date_to)
    if status in ("Unpaid", "Partial", "Paid"):
        conditions.append(f"({PAYMENT_STATUS_SQL}) = %s")
        params.append(status)
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return db.query_all(
        f"{ORDER_SUMMARY_SQL} {where} ORDER BY o.OrderDate DESC, o.OrderID DESC LIMIT {LIST_LIMIT}", params
    )


def recent(limit=8):
    return db.query_all(f"{ORDER_SUMMARY_SQL} ORDER BY o.OrderDate DESC, o.OrderID DESC LIMIT %s", (limit,))


def get(order_id):
    return db.query_one(f"{ORDER_SUMMARY_SQL} WHERE o.OrderID = %s", (order_id,))


def lines(order_id):
    return db.query_all(
        """
        SELECT oi.OrderItemID, oi.ItemID, m.ItemName, oi.Quantity, oi.UnitPrice,
               oi.Quantity * oi.UnitPrice AS LineTotal
        FROM order_item oi
        JOIN menu_item m ON m.ItemID = oi.ItemID
        WHERE oi.OrderID = %s
        ORDER BY oi.OrderItemID
        """,
        (order_id,),
    )


def _current_prices(item_ids):
    placeholders = ", ".join(["%s"] * len(item_ids))
    rows = db.query_all(f"SELECT ItemID, Price FROM menu_item WHERE ItemID IN ({placeholders})", list(item_ids))
    prices = {row["ItemID"]: row["Price"] for row in rows}
    if len(prices) != len(set(item_ids)):
        raise db.ServiceError("One of the selected menu items no longer exists.")
    return prices


def _recalculate_total(order_id):
    db.execute(
        """
        UPDATE orders
        SET TotalAmount = (SELECT COALESCE(SUM(Quantity * UnitPrice), 0) FROM order_item WHERE OrderID = %s)
        WHERE OrderID = %s
        """,
        (order_id, order_id),
    )


def create(customer_id, employee_id, order_lines):
    prices = _current_prices(list(order_lines))
    try:
        with db.transaction():
            order_id = db.execute(
                "INSERT INTO orders (CustomerID, EmployeeID) VALUES (%s, %s)", (customer_id, employee_id)
            )
            for item_id, quantity in order_lines.items():
                db.execute(
                    "INSERT INTO order_item (OrderID, ItemID, Quantity, UnitPrice) VALUES (%s, %s, %s, %s)",
                    (order_id, item_id, quantity, prices[item_id]),
                )
            _recalculate_total(order_id)
        return order_id
    except IntegrityError as exc:
        raise db.integrity_error(exc, missing="Select a valid customer.")


def update(order_id, customer_id, order_lines):
    prices = _current_prices(list(order_lines))
    try:
        with db.transaction():
            locked = db.query_one("SELECT OrderID FROM orders WHERE OrderID = %s FOR UPDATE", (order_id,))
            if locked is None:
                raise db.ServiceError("Order not found.")
            if db.query_one("SELECT 1 AS found FROM payment WHERE OrderID = %s LIMIT 1", (order_id,)):
                raise db.ServiceError("Orders with recorded payments cannot be edited.")
            db.execute("UPDATE orders SET CustomerID = %s WHERE OrderID = %s", (customer_id, order_id))
            existing = {row["ItemID"] for row in lines(order_id)}
            for item_id, quantity in order_lines.items():
                if item_id in existing:
                    db.execute(
                        "UPDATE order_item SET Quantity = %s WHERE OrderID = %s AND ItemID = %s",
                        (quantity, order_id, item_id),
                    )
                else:
                    db.execute(
                        "INSERT INTO order_item (OrderID, ItemID, Quantity, UnitPrice) VALUES (%s, %s, %s, %s)",
                        (order_id, item_id, quantity, prices[item_id]),
                    )
            for item_id in existing - set(order_lines):
                db.execute("DELETE FROM order_item WHERE OrderID = %s AND ItemID = %s", (order_id, item_id))
            _recalculate_total(order_id)
    except IntegrityError as exc:
        raise db.integrity_error(exc, missing="Select a valid customer.")


def delete(order_id):
    try:
        db.execute("DELETE FROM orders WHERE OrderID = %s", (order_id,))
    except IntegrityError as exc:
        raise db.integrity_error(exc, in_use="Orders with recorded payments cannot be deleted.")
