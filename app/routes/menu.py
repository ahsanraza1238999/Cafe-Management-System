from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import validation
from app.db import ServiceError
from app.models import menu
from app.routes.auth import login_required, roles_required

bp = Blueprint("menu", __name__)


def read_item_form():
    category_id = validation.parse_id(request.form.get("category_id"))
    if category_id is None:
        raise ServiceError("Select a category.")
    return (
        validation.required_text(request.form.get("name"), "Item name", 100),
        validation.positive_money(request.form.get("price"), "Price", maximum=999999),
        category_id,
    )


@bp.route("/menu")
@login_required
def index():
    term = request.args.get("q", "").strip()
    category_id = validation.parse_id(request.args.get("category_id"))
    return render_template("menu/list.html", items=menu.items(term, category_id),
                           categories=menu.categories(), term=term, category_id=category_id)


@bp.route("/menu/new", methods=["GET", "POST"])
@roles_required("Admin")
def create_item():
    if request.method == "POST":
        try:
            menu.create_item(*read_item_form())
            flash("Menu item added.", "success")
            return redirect(url_for("menu.index"))
        except ServiceError as error:
            flash(str(error), "error")
    return render_template("menu/item_form.html", item=request.form or None, categories=menu.categories())


@bp.route("/menu/<int:item_id>/edit", methods=["GET", "POST"])
@roles_required("Admin")
def edit_item(item_id):
    item = menu.get_item(item_id) or abort(404)
    if request.method == "POST":
        try:
            menu.update_item(item_id, *read_item_form())
            flash("Menu item updated.", "success")
            return redirect(url_for("menu.index"))
        except ServiceError as error:
            flash(str(error), "error")
            item = {"ItemID": item_id, "ItemName": request.form.get("name"), "Price": request.form.get("price"),
                    "CategoryID": validation.parse_id(request.form.get("category_id"))}
    return render_template("menu/item_form.html", item=item, categories=menu.categories())


@bp.route("/categories", methods=["GET", "POST"])
@roles_required("Admin")
def categories():
    if request.method == "POST":
        try:
            menu.create_category(validation.required_text(request.form.get("name"), "Category name", 60))
            flash("Category added.", "success")
            return redirect(url_for("menu.categories"))
        except ServiceError as error:
            flash(str(error), "error")
    return render_template("menu/categories.html", categories=menu.categories(), editing=None)


@bp.route("/categories/<int:category_id>/edit", methods=["GET", "POST"])
@roles_required("Admin")
def edit_category(category_id):
    category = menu.get_category(category_id) or abort(404)
    if request.method == "POST":
        try:
            menu.update_category(category_id, validation.required_text(request.form.get("name"), "Category name", 60))
            flash("Category updated.", "success")
            return redirect(url_for("menu.categories"))
        except ServiceError as error:
            flash(str(error), "error")
    return render_template("menu/categories.html", categories=menu.categories(), editing=category)


@bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@roles_required("Admin")
def delete_category(category_id):
    try:
        menu.delete_category(category_id)
        flash("Category deleted.", "success")
    except ServiceError as error:
        flash(str(error), "error")
    return redirect(url_for("menu.categories"))
