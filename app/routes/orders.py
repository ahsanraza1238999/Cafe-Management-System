from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app import validation
from app.db import ServiceError
from app.models import customers, menu, orders, payments
from app.routes.auth import login_required, roles_required

bp = Blueprint("orders", __name__, url_prefix="/orders")

PAYMENT_METHODS = ("Cash", "Card", "Mobile Wallet")


def read_lines():
    merged = {}
    for raw_item, raw_quantity in zip(request.form.getlist("item_id"), request.form.getlist("quantity")):
        if not raw_item:
            continue
        item_id = validation.positive_int(raw_item, "Menu item")
        quantity = validation.positive_int(raw_quantity, "Quantity")
        merged[item_id] = merged.get(item_id, 0) + quantity
    if not merged:
        raise ServiceError("An order must contain at least one item.")
    return merged


def read_customer_id():
    customer_id = validation.parse_id(request.form.get("customer_id"))
    if customer_id is None:
        raise ServiceError("Select a customer.")
    return customer_id


def form_context(order=None, selected_lines=None):
    return {
        "order": order,
        "customers": customers.all_for_select(),
        "menu_items": menu.items(),
        "selected_lines": selected_lines or [],
    }


def submitted_lines():
    return [{"ItemID": int(i), "Quantity": q}
            for i, q in zip(request.form.getlist("item_id"), request.form.getlist("quantity")) if i.isdigit()]


@bp.route("/")
@login_required
def index():
    try:
        date_from = validation.optional_date(request.args.get("from"))
        date_to = validation.optional_date(request.args.get("to"))
    except ServiceError as error:
        flash(str(error), "error")
        date_from = date_to = None
    filters = {
        "term": request.args.get("q", "").strip(),
        "customer_id": validation.parse_id(request.args.get("customer_id")),
        "status": request.args.get("status", ""),
        "date_from": date_from,
        "date_to": date_to,
    }
    rows = orders.search(**filters)
    return render_template("orders/list.html", orders=rows, filters=filters, limit=orders.LIST_LIMIT)


@bp.route("/new", methods=["GET", "POST"])
@roles_required("Admin", "Cashier")
def create():
    if request.method == "POST":
        try:
            order_id = orders.create(read_customer_id(), g.user["EmployeeID"], read_lines())
            flash(f"Order #{order_id} created. Record the payment below.", "success")
            return redirect(url_for("orders.detail", order_id=order_id))
        except ServiceError as error:
            flash(str(error), "error")
        order = {"CustomerID": validation.parse_id(request.form.get("customer_id"))}
        return render_template("orders/form.html", **form_context(order, submitted_lines()))
    order = {"CustomerID": validation.parse_id(request.args.get("customer_id")) or 1}
    return render_template("orders/form.html", **form_context(order))


@bp.route("/<int:order_id>")
@login_required
def detail(order_id):
    order = orders.get(order_id) or abort(404)
    return render_template("orders/detail.html", order=order, lines=orders.lines(order_id),
                           payments=payments.for_order(order_id), methods=PAYMENT_METHODS)


@bp.route("/<int:order_id>/edit", methods=["GET", "POST"])
@roles_required("Admin", "Cashier")
def edit(order_id):
    order = orders.get(order_id) or abort(404)
    if order["Paid"] > 0:
        flash("Orders with recorded payments cannot be edited.", "error")
        return redirect(url_for("orders.detail", order_id=order_id))
    selected = orders.lines(order_id)
    if request.method == "POST":
        try:
            orders.update(order_id, read_customer_id(), read_lines())
            flash("Order updated.", "success")
            return redirect(url_for("orders.detail", order_id=order_id))
        except ServiceError as error:
            flash(str(error), "error")
        selected = submitted_lines()
        order = {**order, "CustomerID": validation.parse_id(request.form.get("customer_id"))}
    return render_template("orders/form.html", **form_context(order, selected))


@bp.route("/<int:order_id>/delete", methods=["POST"])
@roles_required("Admin")
def delete(order_id):
    try:
        orders.delete(order_id)
        flash(f"Order #{order_id} deleted.", "success")
        return redirect(url_for("orders.index"))
    except ServiceError as error:
        flash(str(error), "error")
        return redirect(url_for("orders.detail", order_id=order_id))


@bp.route("/<int:order_id>/payments", methods=["POST"])
@roles_required("Admin", "Cashier")
def add_payment(order_id):
    try:
        method = request.form.get("method")
        if method not in PAYMENT_METHODS:
            raise ServiceError("Select a payment method.")
        amount = validation.positive_money(request.form.get("amount"), "Amount")
        payments.record(order_id, amount, method)
        flash("Payment recorded.", "success")
    except ServiceError as error:
        flash(str(error), "error")
    return redirect(url_for("orders.detail", order_id=order_id))
