from pymysql.err import IntegrityError

from app import db


def search(term=""):
    like = f"%{term}%"
    return db.query_all(
        """
        SELECT c.CustomerID, c.Name, c.Phone, COUNT(o.OrderID) AS OrderCount,
               COALESCE(SUM(o.TotalAmount), 0) AS TotalSpent
        FROM customer c
        LEFT JOIN orders o ON o.CustomerID = c.CustomerID
        WHERE c.Name LIKE %s OR c.Phone LIKE %s
        GROUP BY c.CustomerID, c.Name, c.Phone
        ORDER BY c.Name
        """,
        (like, like),
    )


def get(customer_id):
    return db.query_one("SELECT CustomerID, Name, Phone FROM customer WHERE CustomerID = %s", (customer_id,))


def all_for_select():
    return db.query_all("SELECT CustomerID, Name, Phone FROM customer ORDER BY CustomerID = 1 DESC, Name")


def create(name, phone):
    try:
        return db.execute("INSERT INTO customer (Name, Phone) VALUES (%s, %s)", (name, phone))
    except IntegrityError as exc:
        raise db.integrity_error(exc, duplicate="Another customer already uses this phone number.")


def update(customer_id, name, phone):
    try:
        db.execute("UPDATE customer SET Name = %s, Phone = %s WHERE CustomerID = %s", (name, phone, customer_id))
    except IntegrityError as exc:
        raise db.integrity_error(exc, duplicate="Another customer already uses this phone number.")


def delete(customer_id):
    try:
        db.execute("DELETE FROM customer WHERE CustomerID = %s", (customer_id,))
    except IntegrityError as exc:
        raise db.integrity_error(exc, in_use="This customer has orders and cannot be deleted.")
