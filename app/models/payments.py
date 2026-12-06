from decimal import Decimal

from app import db


def for_order(order_id):
    return db.query_all(
        "SELECT PaymentID, PaymentDate, Amount, PaymentMethod FROM payment WHERE OrderID = %s ORDER BY PaymentDate, PaymentID",
        (order_id,),
    )


def search(date_from=None, date_to=None, method=""):
    conditions, params = [], []
    if date_from:
        conditions.append("p.PaymentDate >= %s")
        params.append(date_from)
    if date_to:
        conditions.append("p.PaymentDate < %s + INTERVAL 1 DAY")
        params.append(date_to)
    if method:
        conditions.append("p.PaymentMethod = %s")
        params.append(method)
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return db.query_all(
        f"""
        SELECT p.PaymentID, p.OrderID, p.PaymentDate, p.Amount, p.PaymentMethod, c.Name AS CustomerName
        FROM payment p
        JOIN orders o ON o.OrderID = p.OrderID
        JOIN customer c ON c.CustomerID = o.CustomerID
        {where}
        ORDER BY p.PaymentDate DESC, p.PaymentID DESC
        LIMIT 300
        """,
        params,
    )


def record(order_id, amount, method):
    with db.transaction():
        order = db.query_one("SELECT TotalAmount FROM orders WHERE OrderID = %s FOR UPDATE", (order_id,))
        if order is None:
            raise db.ServiceError("Order not found.")
        paid = db.query_one(
            "SELECT COALESCE(SUM(Amount), 0) AS paid FROM payment WHERE OrderID = %s", (order_id,)
        )["paid"]
        balance = order["TotalAmount"] - Decimal(paid)
        if balance <= 0:
            raise db.ServiceError("This order is already fully paid.")
        if amount > balance:
            raise db.ServiceError(f"Amount exceeds the remaining balance of {balance:.2f}.")
        return db.execute(
            "INSERT INTO payment (OrderID, Amount, PaymentMethod) VALUES (%s, %s, %s)", (order_id, amount, method)
        )
