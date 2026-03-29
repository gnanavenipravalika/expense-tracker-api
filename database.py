import sqlite3
from datetime import datetime

DB_NAME = 'expenses.db'


def get_connection():
    """Create and return a DB connection with row_factory for dict-like rows"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # lets you access columns by name
    return conn


def init_db():
    """Create the expenses table if it doesn't exist"""
    conn = get_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            title    TEXT    NOT NULL,
            amount   REAL    NOT NULL,
            category TEXT    NOT NULL,
            date     TEXT    NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("Database ready.")


def add_expense(title, amount, category):
    """Insert a new expense and return its generated ID"""
    conn = get_connection()
    cursor = conn.execute(
        'INSERT INTO expenses (title, amount, category, date) VALUES (?, ?, ?, ?)',
        (title, amount, category, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    )
    conn.commit()
    expense_id = cursor.lastrowid
    conn.close()
    return expense_id


def get_all_expenses(category=None):
    """Fetch all expenses, with optional category filter"""
    conn = get_connection()
    if category:
        rows = conn.execute(
            'SELECT * FROM expenses WHERE LOWER(category) = LOWER(?) ORDER BY date DESC',
            (category,)
        ).fetchall()
    else:
        rows = conn.execute(
            'SELECT * FROM expenses ORDER BY date DESC'
        ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_expense(expense_id):
    """Delete an expense by ID. Returns True if deleted, False if not found."""
    conn = get_connection()
    cursor = conn.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def get_summary():
    """Return total amount spent per category using SQL GROUP BY"""
    conn = get_connection()
    rows = conn.execute('''
        SELECT
            category,
            COUNT(*)        AS num_expenses,
            ROUND(SUM(amount), 2) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    ''').fetchall()
    conn.close()
    return [dict(row) for row in rows]
