from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from app import validation
from app.db import ServiceError
from app.models import employees
from app.routes.auth import roles_required

bp = Blueprint("employees", __name__, url_prefix="/employees")

ROLES = ("Admin", "Manager", "Cashier")


def read_form(require_password):
    role = request.form.get("role")
    if role not in ROLES:
        raise ServiceError("Select a valid role.")
    password = request.form.get("password", "")
    if require_password and not password:
        raise ServiceError("Password is required.")
    if password and len(password) < 6:
        raise ServiceError("Password must be at least 6 characters.")
    return {
        "name": validation.required_text(request.form.get("name"), "Name", 100),
        "role": role,
        "salary": validation.positive_money(request.form.get("salary"), "Salary", allow_zero=True, maximum=10**8),
        "username": validation.required_text(request.form.get("username"), "Username", 50),
        "password_hash": generate_password_hash(password) if password else None,
    }


@bp.route("/")
@roles_required("Admin")
def index():
    return render_template("employees/list.html", employees=employees.all_employees())


@bp.route("/new", methods=["GET", "POST"])
@roles_required("Admin")
def create():
    if request.method == "POST":
        try:
            employees.create(**read_form(require_password=True))
            flash("Employee added.", "success")
            return redirect(url_for("employees.index"))
        except ServiceError as error:
            flash(str(error), "error")
    return render_template("employees/form.html", employee=request.form or None, roles=ROLES)


@bp.route("/<int:employee_id>/edit", methods=["GET", "POST"])
@roles_required("Admin")
def edit(employee_id):
    employee = employees.get(employee_id) or abort(404)
    if request.method == "POST":
        try:
            values = read_form(require_password=False)
            if employee["Role"] == "Admin" and values["role"] != "Admin" and employees.admin_count() == 1:
                raise ServiceError("The system must keep at least one Admin.")
            employees.update(employee_id, **values)
            flash("Employee updated.", "success")
            return redirect(url_for("employees.index"))
        except ServiceError as error:
            flash(str(error), "error")
            employee = {"EmployeeID": employee_id, "Name": request.form.get("name"), "Role": request.form.get("role"),
                        "Salary": request.form.get("salary"), "Username": request.form.get("username")}
    return render_template("employees/form.html", employee=employee, roles=ROLES)


@bp.route("/<int:employee_id>/delete", methods=["POST"])
@roles_required("Admin")
def delete(employee_id):
    employee = employees.get(employee_id) or abort(404)
    if employee_id == g.user["EmployeeID"]:
        flash("You cannot delete the account you are signed in with.", "error")
    elif employee["Role"] == "Admin" and employees.admin_count() == 1:
        flash("The system must keep at least one Admin.", "error")
    else:
        try:
            employees.delete(employee_id)
            flash("Employee deleted.", "success")
        except ServiceError as error:
            flash(str(error), "error")
    return redirect(url_for("employees.index"))
