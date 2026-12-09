import re
import sqlite3
from contextlib import closing
from pathlib import Path
from time import monotonic

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "securebank.db"
FRAUD = "09_fraud_detection.sql"
CONCEPTS = {
    "Basic filtering": "03_basic_filtering.sql",
    "Aggregations": "04_aggregations.sql",
    "Joins": "05_joins.sql",
    "Window functions": "06_window_functions.sql",
    "Subqueries and CTEs": "07_subqueries_ctes.sql",
    "Views and statements": "08_views_procedures.sql",
    "Fraud detection": FRAUD,
    "Query optimization": "10_query_optimization.sql",
}
READ_FUNCTIONS = {
    "abs", "avg", "cast", "coalesce", "concat", "count", "date", "datetime",
    "dense_rank", "first_value", "glob", "group_concat", "hex", "ifnull", "instr",
    "julianday", "lag", "last_value", "lead", "length", "like", "lower", "ltrim",
    "max", "min", "ntile", "nullif", "printf", "rank", "replace", "round",
    "row_number", "rtrim", "strftime", "substr", "substring", "sum", "time",
    "total", "trim", "typeof", "unicode", "unixepoch", "upper",
}


def project_details():
    return {
        "title": "SecureBank — Digital Banking Database & Financial Analytics System",
        "problem": "How can a bank report on account activity and prioritize unusual transactions for review?",
        "tools": "MySQL, SQLite, Python, Streamlit",
        "status": "Available locally",
    }


def load_queries(filename):
    script = (ROOT / "sqlite" / filename).read_text(encoding="utf-8").strip()
    entries = re.split(r"(?m)(?=^-- )", script)
    return [tuple(entry.strip()[3:].split("\n", 1)) for entry in entries if entry.strip()]


def authorize_read(action, first, second, database, source):
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and (second or "").lower() in READ_FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def run_query(sql, *, custom=False):
    if custom and not re.match(r"\s*SELECT\b", sql, re.IGNORECASE):
        raise ValueError("Enter one statement beginning with SELECT.")

    with closing(sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)) as connection:
        connection.execute("PRAGMA query_only = ON")
        connection.set_authorizer(authorize_read)
        connection.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 16_000)
        connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 128_000 if custom else 2_000_000)
        connection.setlimit(sqlite3.SQLITE_LIMIT_COLUMN, 100)
        deadline = monotonic() + 2.0
        connection.set_progress_handler(lambda: int(monotonic() >= deadline), 1000)
        cursor = connection.execute(sql)
        names = [column[0] for column in cursor.description]
        if len(set(names)) != len(names):
            names = [f"{index}. {name}" for index, name in enumerate(names, 1)]
        if custom:
            rows = cursor.fetchmany(201)
            return pd.DataFrame.from_records(rows[:200], columns=names), len(rows) > 200
        return pd.DataFrame.from_records(cursor.fetchall(), columns=names)
