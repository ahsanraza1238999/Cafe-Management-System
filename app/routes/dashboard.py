from flask import Blueprint, render_template

from app.models import orders, reports
from app.routes.auth import login_required

bp = Blueprint("dashboard", __name__)


@bp.route("/")
@login_required
def index():
    return render_template("dashboard.html", snapshot=reports.dashboard_snapshot(), recent_orders=orders.recent())
