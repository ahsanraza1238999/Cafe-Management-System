USE cafe_management;

-- 1. Order history with customer, cashier and payment status (JOIN + derived table)
SELECT o.OrderID, o.OrderDate, c.Name AS Customer, e.Name AS HandledBy, o.TotalAmount,
       COALESCE(p.Paid, 0) AS Paid,
       CASE WHEN COALESCE(p.Paid, 0) = 0 THEN 'Unpaid'
            WHEN p.Paid < o.TotalAmount THEN 'Partial' ELSE 'Paid' END AS PaymentStatus
FROM orders o
JOIN customer c ON c.CustomerID = o.CustomerID
JOIN employee e ON e.EmployeeID = o.EmployeeID
LEFT JOIN (SELECT OrderID, SUM(Amount) AS Paid FROM payment GROUP BY OrderID) p ON p.OrderID = o.OrderID
ORDER BY o.OrderDate DESC
LIMIT 20;

-- 2. Lines of one order (junction table resolving Orders <-> Menu_Item M:N)
SELECT oi.OrderItemID, m.ItemName, oi.Quantity, oi.UnitPrice, oi.Quantity * oi.UnitPrice AS LineTotal
FROM order_item oi
JOIN menu_item m ON m.ItemID = oi.ItemID
WHERE oi.OrderID = 1;

-- 3. Daily sales report (aggregate functions)
SELECT COUNT(*) AS Orders, SUM(TotalAmount) AS Sales, AVG(TotalAmount) AS AverageOrder
FROM orders
WHERE OrderDate >= CURDATE() AND OrderDate < CURDATE() + INTERVAL 1 DAY;

-- 4. Collections per payment method for today (GROUP BY)
SELECT PaymentMethod, COUNT(*) AS Payments, SUM(Amount) AS Collected
FROM payment
WHERE PaymentDate >= CURDATE()
GROUP BY PaymentMethod
ORDER BY Collected DESC;

-- 5. Top selling items, last 30 days (multi-table JOIN, GROUP BY, ORDER BY)
SELECT m.ItemName, c.CategoryName, SUM(oi.Quantity) AS QuantitySold, SUM(oi.Quantity * oi.UnitPrice) AS Revenue
FROM order_item oi
JOIN orders o ON o.OrderID = oi.OrderID
JOIN menu_item m ON m.ItemID = oi.ItemID
JOIN category c ON c.CategoryID = m.CategoryID
WHERE o.OrderDate >= CURDATE() - INTERVAL 30 DAY
GROUP BY m.ItemID, m.ItemName, c.CategoryName
ORDER BY Revenue DESC
LIMIT 5;

-- 6. Customers who spent more than the average customer (subquery)
SELECT c.Name, SUM(o.TotalAmount) AS TotalSpent
FROM customer c
JOIN orders o ON o.CustomerID = c.CustomerID
GROUP BY c.CustomerID, c.Name
HAVING SUM(o.TotalAmount) > (SELECT AVG(Spent) FROM (SELECT SUM(TotalAmount) AS Spent FROM orders GROUP BY CustomerID) t)
ORDER BY TotalSpent DESC;

-- 7. Orders that still have an outstanding balance (anti-join logic with HAVING)
SELECT o.OrderID, o.TotalAmount, COALESCE(SUM(p.Amount), 0) AS Paid, o.TotalAmount - COALESCE(SUM(p.Amount), 0) AS Balance
FROM orders o
LEFT JOIN payment p ON p.OrderID = o.OrderID
GROUP BY o.OrderID, o.TotalAmount
HAVING Balance > 0;

-- 8. Creating an order is one transaction (order + lines + total stay consistent)
START TRANSACTION;
INSERT INTO orders (CustomerID, EmployeeID) VALUES (1, 3);
SET @new_order = LAST_INSERT_ID();
INSERT INTO order_item (OrderID, ItemID, Quantity, UnitPrice)
SELECT @new_order, ItemID, 2, Price FROM menu_item WHERE ItemID = 2;
UPDATE orders
SET TotalAmount = (SELECT SUM(Quantity * UnitPrice) FROM order_item WHERE OrderID = @new_order)
WHERE OrderID = @new_order;
SELECT * FROM orders WHERE OrderID = @new_order;
ROLLBACK;
