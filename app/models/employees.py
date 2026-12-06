from pymysql.err import IntegrityError

from app import db


def all_employees():
    return db.query_all(
        """
        SELECT e.EmployeeID, e.Name, e.Role, e.Salary, e.Username, COUNT(o.OrderID) AS OrdersHandled
        FROM employee e
        LEFT JOIN orders o ON o.EmployeeID = e.EmployeeID
        GROUP BY e.EmployeeID, e.Name, e.Role, e.Salary, e.Username
        ORDER BY FIELD(e.Role, 'Admin', 'Manager', 'Cashier'), e.Name
        """
    )


def get(employee_id):
    return db.query_one(
        "SELECT EmployeeID, Name, Role, Salary, Username, PasswordHash FROM employee WHERE EmployeeID = %s",
        (employee_id,),
    )


def get_by_username(username):
    return db.query_one(
        "SELECT EmployeeID, Name, Role, PasswordHash FROM employee WHERE Username = %s", (username,)
    )


def admin_count():
    return db.query_one("SELECT COUNT(*) AS n FROM employee WHERE Role = 'Admin'")["n"]


def create(name, role, salary, username, password_hash):
    try:
        return db.execute(
            "INSERT INTO employee (Name, Role, Salary, Username, PasswordHash) VALUES (%s, %s, %s, %s, %s)",
            (name, role, salary, username, password_hash),
        )
    except IntegrityError as exc:
        raise db.integrity_error(exc, duplicate="This username is already taken.")


def update(employee_id, name, role, salary, username, password_hash=None):
    try:
        if password_hash:
            db.execute(
                "UPDATE employee SET Name=%s, Role=%s, Salary=%s, Username=%s, PasswordHash=%s WHERE EmployeeID=%s",
                (name, role, salary, username, password_hash, employee_id),
            )
        else:
            db.execute(
                "UPDATE employee SET Name=%s, Role=%s, Salary=%s, Username=%s WHERE EmployeeID=%s",
                (name, role, salary, username, employee_id),
            )
    except IntegrityError as exc:
        raise db.integrity_error(exc, duplicate="This username is already taken.")


def delete(employee_id):
    try:
        db.execute("DELETE FROM employee WHERE EmployeeID = %s", (employee_id,))
    except IntegrityError as exc:
        raise db.integrity_error(exc, in_use="This employee has handled orders and cannot be deleted.")
