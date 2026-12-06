from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import validation
from app.db import ServiceError
from app.models import customers
from app.routes.auth import login_required, roles_required

bp = Blueprint("customers", __name__, url_prefix="/customers")


def read_form():
    return (
        validation.required_text(request.form.get("name"), "Name", 100),
        validation.optional_phone(request.form.get("phone")),
    )


@bp.route("/")
@login_required
def index():
    term = request.args.get("q", "").strip()
    return render_template("customers/list.html", customers=customers.search(term), term=term)


@bp.route("/new", methods=["GET", "POST"])
@roles_required("Admin", "Cashier")
def create():
    if request.method == "POST":
        try:
            customers.create(*read_form())
            flash("Customer added.", "success")
            return redirect(url_for("customers.index"))
        except ServiceError as error:
            flash(str(error), "error")
    return render_template("customers/form.html", customer=request.form or None)


@bp.route("/<int:customer_id>/edit", methods=["GET", "POST"])
@roles_required("Admin", "Cashier")
def edit(customer_id):
    customer = customers.get(customer_id) or abort(404)
    if request.method == "POST":
        try:
            customers.update(customer_id, *read_form())
            flash("Customer updated.", "success")
            return redirect(url_for("customers.index"))
        except ServiceError as error:
            flash(str(error), "error")
            customer = {"CustomerID": customer_id, "Name": request.form.get("name"), "Phone": request.form.get("phone")}
    return render_template("customers/form.html", customer=customer)


@bp.route("/<int:customer_id>/delete", methods=["POST"])
@roles_required("Admin")
def delete(customer_id):
    if customer_id == 1:
        flash("The default walk-in customer cannot be deleted.", "error")
    else:
        try:
            customers.delete(customer_id)
            flash("Customer deleted.", "success")
        except ServiceError as error:
            flash(str(error), "error")
    return redirect(url_for("customers.index"))
