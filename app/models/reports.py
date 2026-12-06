from app import db


def today():
    return db.query_one("SELECT CURDATE() AS today")["today"]


def dashboard_snapshot():
    return db.query_one(
        """
        SELECT
            (SELECT COUNT(*) FROM orders WHERE OrderDate >= CURDATE()) AS OrdersToday,
            (SELECT COALESCE(SUM(TotalAmount), 0) FROM orders WHERE OrderDate >= CURDATE()) AS SalesToday,
            (SELECT COALESCE(SUM(Amount), 0) FROM payment WHERE PaymentDate >= CURDATE()) AS CollectedToday,
            (SELECT COALESCE(SUM(o.TotalAmount - COALESCE(p.Paid, 0)), 0)
               FROM orders o
               LEFT JOIN (SELECT OrderID, SUM(Amount) AS Paid FROM payment GROUP BY OrderID) p
                      ON p.OrderID = o.OrderID) AS Outstanding
        """
    )


def daily_summary(day):
    return db.query_one(
        """
        SELECT COUNT(*) AS OrderCount, COALESCE(SUM(TotalAmount), 0) AS Sales,
               COALESCE(AVG(TotalAmount), 0) AS AverageOrder
        FROM orders
        WHERE OrderDate >= %s AND OrderDate < %s + INTERVAL 1 DAY
        """,
        (day, day),
    )


def daily_collections(day):
    return db.query_all(
        """
        SELECT PaymentMethod, COUNT(*) AS PaymentCount, SUM(Amount) AS Collected
        FROM payment
        WHERE PaymentDate >= %s AND PaymentDate < %s + INTERVAL 1 DAY
        GROUP BY PaymentMethod
        ORDER BY Collected DESC
        """,
        (day, day),
    )


def items_sold(date_from, date_to):
    return db.query_all(
        """
        SELECT m.ItemID, m.ItemName, c.CategoryName,
               SUM(oi.Quantity) AS QuantitySold, SUM(oi.Quantity * oi.UnitPrice) AS Revenue
        FROM order_item oi
        JOIN orders o ON o.OrderID = oi.OrderID
        JOIN menu_item m ON m.ItemID = oi.ItemID
        JOIN category c ON c.CategoryID = m.CategoryID
        WHERE o.OrderDate >= %s AND o.OrderDate < %s + INTERVAL 1 DAY
        GROUP BY m.ItemID, m.ItemName, c.CategoryName
        ORDER BY Revenue DESC
        """,
        (date_from, date_to),
    )


def range_summary(date_from, date_to):
    return db.query_one(
        """
        SELECT COUNT(*) AS OrderCount, COALESCE(SUM(TotalAmount), 0) AS Sales,
               COALESCE(AVG(TotalAmount), 0) AS AverageOrder
        FROM orders
        WHERE OrderDate >= %s AND OrderDate < %s + INTERVAL 1 DAY
        """,
        (date_from, date_to),
    )


def sales_by_day(date_from, date_to):
    return db.query_all(
        """
        SELECT DATE(OrderDate) AS Day, COUNT(*) AS OrderCount, SUM(TotalAmount) AS Sales
        FROM orders
        WHERE OrderDate >= %s AND OrderDate < %s + INTERVAL 1 DAY
        GROUP BY DATE(OrderDate)
        ORDER BY Day
        """,
        (date_from, date_to),
    )


def sales_by_category(date_from, date_to):
    return db.query_all(
        """
        SELECT c.CategoryName, SUM(oi.Quantity) AS QuantitySold, SUM(oi.Quantity * oi.UnitPrice) AS Revenue
        FROM order_item oi
        JOIN orders o ON o.OrderID = oi.OrderID
        JOIN menu_item m ON m.ItemID = oi.ItemID
        JOIN category c ON c.CategoryID = m.CategoryID
        WHERE o.OrderDate >= %s AND o.OrderDate < %s + INTERVAL 1 DAY
        GROUP BY c.CategoryID, c.CategoryName
        ORDER BY Revenue DESC
        """,
        (date_from, date_to),
    )


def sales_by_employee(date_from, date_to):
    return db.query_all(
        """
        SELECT e.Name, e.Role, COUNT(o.OrderID) AS OrderCount, SUM(o.TotalAmount) AS Sales
        FROM orders o
        JOIN employee e ON e.EmployeeID = o.EmployeeID
        WHERE o.OrderDate >= %s AND o.OrderDate < %s + INTERVAL 1 DAY
        GROUP BY e.EmployeeID, e.Name, e.Role
        ORDER BY Sales DESC
        """,
        (date_from, date_to),
    )
