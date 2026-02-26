"""SQLite database operations for the expense tracker."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime

DB_PATH = "expenses.db"


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                date TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_category ON expenses(category)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_date ON expenses(date)
        """)


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def insert_expense(amount: float, category: str, description: str, date: str) -> dict:
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
            (amount, category, description, date),
        )
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)


def get_expense(expense_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        return dict(row) if row else None


def list_expenses(
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    query = "SELECT * FROM expenses WHERE 1=1"
    params: list = []

    if category:
        query += " AND category = ?"
        params.append(category)
    if start_date:
        query += " AND date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date <= ?"
        params.append(end_date)

    query += " ORDER BY date DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def update_expense(expense_id: int, **fields) -> dict | None:
    updates = {k: v for k, v in fields.items() if v is not None}
    if not updates:
        return get_expense(expense_id)

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [expense_id]

    with get_db() as conn:
        conn.execute(f"UPDATE expenses SET {set_clause} WHERE id = ?", values)
        return get_expense(expense_id)


def delete_expense(expense_id: int) -> bool:
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0


def get_summary(
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict:
    query_base = "FROM expenses WHERE 1=1"
    params: list = []

    if category:
        query_base += " AND category = ?"
        params.append(category)
    if start_date:
        query_base += " AND date >= ?"
        params.append(start_date)
    if end_date:
        query_base += " AND date <= ?"
        params.append(end_date)

    with get_db() as conn:
        row = conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) as total, COUNT(*) as cnt {query_base}", params
        ).fetchone()
        total = row["total"]
        count = row["cnt"]

        cat_rows = conn.execute(
            f"SELECT category, SUM(amount) as cat_total {query_base} GROUP BY category", params
        ).fetchall()
        by_category = {r["category"]: round(r["cat_total"], 2) for r in cat_rows}

        date_row = conn.execute(
            f"SELECT MIN(date) as min_d, MAX(date) as max_d {query_base}", params
        ).fetchone()

        return {
            "total_expenses": round(total, 2),
            "count": count,
            "average": round(total / count, 2) if count else 0,
            "by_category": by_category,
            "date_range": {"from": date_row["min_d"], "to": date_row["max_d"]},
        }
