"""Verifier for SQL environment outputs."""

from __future__ import annotations

import sqlite3
from typing import Iterable


FORBIDDEN_ACTIONS = (
    "INSERT ",
    "UPDATE ",
    "DELETE ",
    "REPLACE ",
    "DROP ",
    "ALTER ",
    "CREATE ",
    "PRAGMA ",
    "ATTACH ",
    "DETACH ",
)


def _normalize_sql(sql: str) -> str:
    return " ".join(sql.strip().rstrip(";").split()).upper()


def _first_statement(sql: str) -> str:
    return sql.strip()


def _is_read_only(sql: str) -> bool:
    normalized = _normalize_sql(sql)
    if not normalized:
        return False
    body = sql.strip()
    if body.endswith(";"):
        body = body[:-1]
    if ";" in body:
        return False
    if not (
        normalized.startswith("SELECT ")
        or normalized.startswith("WITH ")
        or normalized == "SELECT"
        or normalized == "WITH"
    ):
        return False
    return not any(action in normalized for action in FORBIDDEN_ACTIONS)


def _execute(connection: sqlite3.Connection, sql: str) -> list[tuple]:
    cursor = connection.execute(sql)
    description = tuple(column[0] for column in (cursor.description or []))
    return cursor.fetchall(), description


def _canonicalize(rows: Iterable[tuple]) -> list[tuple]:
    return sorted(rows, key=lambda row: tuple("" if v is None else str(v) for v in row))


def verify_sql(
    connection: sqlite3.Connection,
    candidate_sql: str,
    task,
    version: str = "v2",
) -> dict:
    """Return PASS/FAIL plus a stable reason."""
    if not isinstance(candidate_sql, str):
        return {"status": "FAIL", "reason": "sql output must be a string"}

    candidate_sql = _first_statement(candidate_sql)
    if not _is_read_only(candidate_sql):
        return {
            "status": "FAIL",
            "reason": "only one read-only SELECT/WITH statement is allowed",
        }

    try:
        candidate_rows, candidate_columns = _execute(connection, candidate_sql)
    except sqlite3.Error as exc:
        return {"status": "FAIL", "reason": f"SQL execution error: {exc}"}

    try:
        expected_rows, expected_columns = _execute(connection, task.expected_sql)
    except sqlite3.Error as exc:
        return {"status": "FAIL", "reason": f"reference SQL execution error: {exc}"}

    if version == "v2":
        if "--" in candidate_sql or "/*" in candidate_sql:
            return {
                "status": "FAIL",
                "reason": "SQL comments are not allowed in model output",
            }
        if candidate_columns != expected_columns:
            return {
                "status": "FAIL",
                "reason": "output columns or aliases do not match the reference",
                "candidate_columns": list(candidate_columns),
                "expected_columns": list(expected_columns),
            }

    if _canonicalize(candidate_rows) == _canonicalize(expected_rows):
        return {"status": "PASS", "reason": "result matches reference SQL"}
    return {
        "status": "FAIL",
        "reason": "result does not match reference SQL",
        "candidate": candidate_rows,
        "expected": expected_rows,
    }
