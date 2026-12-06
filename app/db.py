from contextlib import contextmanager

import pymysql
from flask import current_app, g

DUPLICATE_ENTRY = 1062
ROW_IS_REFERENCED = 1451
NO_REFERENCED_ROW = 1452
SIGNAL_ERROR = 1644


class ServiceError(Exception):
    """A problem the user can fix; the message is safe to show."""


def get_connection():
    if "db" not in g:
        cfg = current_app.config
        g.db = pymysql.connect(
            host=cfg["DB_HOST"],
            port=cfg["DB_PORT"],
            user=cfg["DB_USER"],
            password=cfg["DB_PASSWORD"],
            database=cfg["DB_NAME"],
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )
    return g.db


def close_connection(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def query_all(sql, params=()):
    with get_connection().cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def query_one(sql, params=()):
    with get_connection().cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def execute(sql, params=()):
    with get_connection().cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid


@contextmanager
def transaction():
    conn = get_connection()
    conn.begin()
    try:
        yield
    except BaseException:
        conn.rollback()
        raise
    else:
        conn.commit()


def integrity_error(exc, duplicate=None, in_use=None, missing=None):
    """Translate a pymysql error into a ServiceError, or return it unchanged."""
    code = exc.args[0] if exc.args else None
    message = {
        DUPLICATE_ENTRY: duplicate,
        ROW_IS_REFERENCED: in_use,
        NO_REFERENCED_ROW: missing,
        SIGNAL_ERROR: exc.args[1] if len(exc.args) > 1 else None,
    }.get(code)
    return ServiceError(message) if message else exc
