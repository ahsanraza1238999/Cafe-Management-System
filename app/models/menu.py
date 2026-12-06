from pymysql.err import IntegrityError

from app import db


def categories():
    return db.query_all(
        """
        SELECT c.CategoryID, c.CategoryName, COUNT(m.ItemID) AS ItemCount
        FROM category c
        LEFT JOIN menu_item m ON m.CategoryID = c.CategoryID
        GROUP BY c.CategoryID, c.CategoryName
        ORDER BY c.CategoryName
        """
    )


def get_category(category_id):
    return db.query_one("SELECT CategoryID, CategoryName FROM category WHERE CategoryID = %s", (category_id,))


def create_category(name):
    try:
        return db.execute("INSERT INTO category (CategoryName) VALUES (%s)", (name,))
    except IntegrityError as exc:
        raise db.integrity_error(exc, duplicate="A category with this name already exists.")


def update_category(category_id, name):
    try:
        db.execute("UPDATE category SET CategoryName = %s WHERE CategoryID = %s", (name, category_id))
    except IntegrityError as exc:
        raise db.integrity_error(exc, duplicate="A category with this name already exists.")


def delete_category(category_id):
    try:
        db.execute("DELETE FROM category WHERE CategoryID = %s", (category_id,))
    except IntegrityError as exc:
        raise db.integrity_error(exc, in_use="This category still contains menu items.")


def items(term="", category_id=None):
    sql = """
        SELECT m.ItemID, m.ItemName, m.Price, m.CategoryID, c.CategoryName
        FROM menu_item m
        JOIN category c ON c.CategoryID = m.CategoryID
        WHERE m.ItemName LIKE %s
    """
    params = [f"%{term}%"]
    if category_id:
        sql += " AND m.CategoryID = %s"
        params.append(category_id)
    return db.query_all(sql + " ORDER BY c.CategoryName, m.ItemName", params)


def get_item(item_id):
    return db.query_one("SELECT ItemID, ItemName, Price, CategoryID FROM menu_item WHERE ItemID = %s", (item_id,))


def create_item(name, price, category_id):
    try:
        return db.execute(
            "INSERT INTO menu_item (ItemName, Price, CategoryID) VALUES (%s, %s, %s)", (name, price, category_id)
        )
    except IntegrityError as exc:
        raise db.integrity_error(
            exc, duplicate="A menu item with this name already exists.", missing="Select a valid category."
        )


def update_item(item_id, name, price, category_id):
    try:
        db.execute(
            "UPDATE menu_item SET ItemName = %s, Price = %s, CategoryID = %s WHERE ItemID = %s",
            (name, price, category_id, item_id),
        )
    except IntegrityError as exc:
        raise db.integrity_error(
            exc, duplicate="A menu item with this name already exists.", missing="Select a valid category."
        )
