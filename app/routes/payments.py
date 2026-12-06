from flask import Blueprint, flash, render_template, request

from app import validation
from app.db import ServiceError
from app.models import payments
from app.routes.auth import login_required

bp = Blueprint("payments", __name__, url_prefix="/payments")


@bp.route("/")
@login_required
def index():
    try:
        date_from = validation.optional_date(request.args.get("from"))
        date_to = validation.optional_date(request.args.get("to"))
    except ServiceError as error:
        flash(str(error), "error")
        date_from = date_to = None
    method = request.args.get("method", "")
    rows = payments.search(date_from, date_to, method)
    return render_template("payments/list.html", payments=rows, date_from=date_from, date_to=date_to, method=method,
                           total=sum(row["Amount"] for row in rows))
