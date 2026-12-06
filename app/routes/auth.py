from functools import wraps

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from app.models import employees

bp = Blueprint("auth", __name__)

MENU_BY_ROLE = {
    "Admin": ("dashboard", "orders", "customers", "menu", "categories", "employees", "payments", "reports"),
    "Manager": ("dashboard", "orders", "customers", "menu", "payments", "reports"),
    "Cashier": ("dashboard", "orders", "customers", "menu", "payments"),
}


@bp.before_app_request
def load_current_user():
    employee_id = session.get("employee_id")
    g.user = employees.get(employee_id) if employee_id else None
    if employee_id and g.user is None:
        session.clear()


@bp.app_context_processor
def inject_user():
    role = g.user["Role"] if g.get("user") else None
    return {"current_user": g.get("user"), "nav": MENU_BY_ROLE.get(role, ())}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user["Role"] not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        employee = employees.get_by_username(username)
        if employee and check_password_hash(employee["PasswordHash"], request.form.get("password", "")):
            session.clear()
            session["employee_id"] = employee["EmployeeID"]
            target = request.args.get("next", "")
            return redirect(target if target.startswith("/") and not target.startswith("//") else url_for("dashboard.index"))
        flash("Incorrect username or password.", "error")
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
