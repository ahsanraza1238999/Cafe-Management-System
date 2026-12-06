import secrets
from decimal import Decimal

import pymysql
from flask import Flask, abort, render_template, request, session
from markupsafe import Markup

from app import db
from app.config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.teardown_appcontext(db.close_connection)

    register_security(app)
    register_template_helpers(app)
    register_blueprints(app)
    register_error_handlers(app)
    return app


def register_security(app):
    @app.before_request
    def verify_csrf_token():
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            if not sent or not secrets.compare_digest(sent, session.get("csrf_token", "")):
                abort(400, "Your session expired. Please reload the page and try again.")


def register_template_helpers(app):
    @app.context_processor
    def inject_helpers():
        def csrf_field():
            token = session.setdefault("csrf_token", secrets.token_hex(16))
            return Markup(f'<input type="hidden" name="csrf_token" value="{token}">')

        return {"csrf_field": csrf_field, "currency": app.config["CURRENCY"]}

    @app.template_filter("money")
    def money(value):
        return f"{app.config['CURRENCY']} {Decimal(value or 0):,.2f}"

    @app.template_filter("datetime")
    def format_datetime(value):
        return value.strftime("%d %b %Y, %I:%M %p") if value else ""

    @app.template_filter("date")
    def format_date(value):
        return value.strftime("%d %b %Y") if value else ""


def register_blueprints(app):
    from app.routes import auth, customers, dashboard, employees, menu, orders, payments, reports

    for module in (auth, dashboard, customers, employees, menu, orders, payments, reports):
        app.register_blueprint(module.bp)


def register_error_handlers(app):
    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, title="Access denied",
                               message="Your role does not have permission to view this page."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, title="Page not found",
                               message="The record or page you asked for does not exist."), 404

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, title="Request rejected",
                               message=error.description), 400

    @app.errorhandler(pymysql.err.OperationalError)
    def database_unavailable(_error):
        return render_template("error.html", code=503, title="Database unavailable",
                               message="The application could not reach MySQL. Check that the server is running "
                                       "and that the settings in .env are correct."), 503
