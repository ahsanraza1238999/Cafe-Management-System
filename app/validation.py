import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from app.db import ServiceError

PHONE_PATTERN = re.compile(r"^[0-9+()\- ]{7,20}$")


def required_text(value, label, max_length):
    text = (value or "").strip()
    if not text:
        raise ServiceError(f"{label} is required.")
    if len(text) > max_length:
        raise ServiceError(f"{label} must be at most {max_length} characters.")
    return text


def optional_phone(value):
    text = (value or "").strip()
    if not text:
        return None
    if not PHONE_PATTERN.match(text):
        raise ServiceError("Phone must contain 7-20 digits, spaces, +, - or parentheses.")
    return text


def positive_money(value, label, allow_zero=False, maximum=Decimal("99999999")):
    try:
        amount = Decimal((value or "").strip()).quantize(Decimal("0.01"))
    except InvalidOperation:
        raise ServiceError(f"{label} must be a number.")
    if amount < 0 or (amount == 0 and not allow_zero):
        raise ServiceError(f"{label} must be greater than zero." if not allow_zero else f"{label} cannot be negative.")
    if amount > maximum:
        raise ServiceError(f"{label} is too large.")
    return amount


def positive_int(value, label):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ServiceError(f"{label} must be a whole number.")
    if number <= 0:
        raise ServiceError(f"{label} must be greater than zero.")
    return number


def optional_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ServiceError("Dates must use the YYYY-MM-DD format.")


def parse_id(value):
    return int(value) if value and str(value).isdigit() else None

