DROP DATABASE IF EXISTS cafe_management;
CREATE DATABASE cafe_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cafe_management;

CREATE TABLE customer (
    CustomerID INT UNSIGNED NOT NULL AUTO_INCREMENT,
    Name       VARCHAR(100) NOT NULL,
    Phone      VARCHAR(20)  NULL,
    PRIMARY KEY (CustomerID),
    CONSTRAINT uq_customer_phone UNIQUE (Phone),
    CONSTRAINT ck_customer_name CHECK (CHAR_LENGTH(TRIM(Name)) > 0)
) ENGINE=InnoDB;

CREATE TABLE employee (
    EmployeeID   INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    Name         VARCHAR(100)  NOT NULL,
    Role         VARCHAR(20)   NOT NULL,
    Salary       DECIMAL(10,2) NOT NULL,
    Username     VARCHAR(50)   NOT NULL,
    PasswordHash VARCHAR(255)  NOT NULL,
    PRIMARY KEY (EmployeeID),
    CONSTRAINT uq_employee_username UNIQUE (Username),
    CONSTRAINT ck_employee_role CHECK (Role IN ('Admin', 'Cashier', 'Manager')),
    CONSTRAINT ck_employee_salary CHECK (Salary >= 0),
    CONSTRAINT ck_employee_name CHECK (CHAR_LENGTH(TRIM(Name)) > 0)
) ENGINE=InnoDB;

CREATE TABLE category (
    CategoryID   INT UNSIGNED NOT NULL AUTO_INCREMENT,
    CategoryName VARCHAR(60)  NOT NULL,
    PRIMARY KEY (CategoryID),
    CONSTRAINT uq_category_name UNIQUE (CategoryName),
    CONSTRAINT ck_category_name CHECK (CHAR_LENGTH(TRIM(CategoryName)) > 0)
) ENGINE=InnoDB;

CREATE TABLE menu_item (
    ItemID     INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    ItemName   VARCHAR(100)  NOT NULL,
    Price      DECIMAL(8,2)  NOT NULL,
    CategoryID INT UNSIGNED  NOT NULL,
    PRIMARY KEY (ItemID),
    CONSTRAINT uq_menu_item_name UNIQUE (ItemName),
    CONSTRAINT ck_menu_item_price CHECK (Price > 0),
    CONSTRAINT fk_menu_item_category FOREIGN KEY (CategoryID)
        REFERENCES category (CategoryID) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE orders (
    OrderID     INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    CustomerID  INT UNSIGNED  NOT NULL,
    EmployeeID  INT UNSIGNED  NOT NULL,
    OrderDate   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    TotalAmount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    PRIMARY KEY (OrderID),
    CONSTRAINT ck_orders_total CHECK (TotalAmount >= 0),
    CONSTRAINT fk_orders_customer FOREIGN KEY (CustomerID)
        REFERENCES customer (CustomerID) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_orders_employee FOREIGN KEY (EmployeeID)
        REFERENCES employee (EmployeeID) ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_orders_date (OrderDate),
    INDEX idx_orders_customer (CustomerID),
    INDEX idx_orders_employee (EmployeeID)
) ENGINE=InnoDB;

CREATE TABLE order_item (
    OrderItemID INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    OrderID     INT UNSIGNED  NOT NULL,
    ItemID      INT UNSIGNED  NOT NULL,
    Quantity    INT UNSIGNED  NOT NULL,
    UnitPrice   DECIMAL(8,2)  NOT NULL,
    PRIMARY KEY (OrderItemID),
    CONSTRAINT uq_order_item_line UNIQUE (OrderID, ItemID),
    CONSTRAINT ck_order_item_quantity CHECK (Quantity > 0),
    CONSTRAINT ck_order_item_price CHECK (UnitPrice > 0),
    CONSTRAINT fk_order_item_order FOREIGN KEY (OrderID)
        REFERENCES orders (OrderID) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_order_item_menu_item FOREIGN KEY (ItemID)
        REFERENCES menu_item (ItemID) ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_order_item_item (ItemID)
) ENGINE=InnoDB;

CREATE TABLE payment (
    PaymentID     INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    OrderID       INT UNSIGNED  NOT NULL,
    PaymentDate   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Amount        DECIMAL(10,2) NOT NULL,
    PaymentMethod VARCHAR(20)   NOT NULL,
    PRIMARY KEY (PaymentID),
    CONSTRAINT ck_payment_amount CHECK (Amount > 0),
    CONSTRAINT ck_payment_method CHECK (PaymentMethod IN ('Cash', 'Card', 'Mobile Wallet')),
    CONSTRAINT fk_payment_order FOREIGN KEY (OrderID)
        REFERENCES orders (OrderID) ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_payment_order (OrderID),
    INDEX idx_payment_date (PaymentDate)
) ENGINE=InnoDB;

DELIMITER //
CREATE TRIGGER trg_order_item_keep_last_line
BEFORE DELETE ON order_item
FOR EACH ROW
BEGIN
    IF (SELECT COUNT(*) FROM order_item WHERE OrderID = OLD.OrderID) = 1 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'An order must contain at least one order item.';
    END IF;
END//
DELIMITER ;
