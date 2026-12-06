from datetime import timedelta

from flask import Blueprint, flash, render_template, request

from app import validation
from app.db import ServiceError
from app.models import reports
from app.routes.auth import roles_required

bp = Blueprint("reports", __name__, url_prefix="/reports")


def date_arg(name, default):
    try:
        return validation.optional_date(request.args.get(name)) or default
    except ServiceError as error:
        flash(str(error), "error")
        return default


@bp.route("/daily")
@roles_required("Admin", "Manager")
def daily():
    day = date_arg("date", reports.today())
    return render_template("reports/daily.html", day=day, summary=reports.daily_summary(day),
                           collections=reports.daily_collections(day), items=reports.items_sold(day, day))


@bp.route("/sales")
@roles_required("Admin", "Manager")
def sales():
    default_to = reports.today()
    date_to = date_arg("to", default_to)
    date_from = date_arg("from", date_to - timedelta(days=29))
    if date_from > date_to:
        flash("The start date must not be after the end date.", "error")
        date_from, date_to = date_to - timedelta(days=29), date_to
    by_day = reports.sales_by_day(date_from, date_to)
    return render_template(
        "reports/sales.html", date_from=date_from, date_to=date_to,
        summary=reports.range_summary(date_from, date_to), by_day=by_day,
        peak=max((row["Sales"] for row in by_day), default=0),
        by_category=reports.sales_by_category(date_from, date_to),
        by_employee=reports.sales_by_employee(date_from, date_to),
        top_items=reports.items_sold(date_from, date_to)[:5],
    )
