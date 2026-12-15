
import sqlite3
from contextlib import closing

DB_NAME = "expenses.db"


# Safe database connection
def get_connection():
    conn = sqlite3.connect(
        DB_NAME,
        timeout=10
    )
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


# Create expenses table
def create_table():
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL,
                    category TEXT NOT NULL,
                    expense_date TEXT NOT NULL,
                    description TEXT
                )
            """)


# Add expense
def add_expense(amount, category, expense_date, description):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                INSERT INTO expenses
                (amount, category, expense_date, description)
                VALUES (?, ?, ?, ?)
            """, (amount, category, expense_date, description))


# Get all expenses
def get_all_expenses():
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            SELECT * FROM expenses
            ORDER BY expense_date DESC, id DESC
        """)
        return cursor.fetchall()


# Update expense
def update_expense(
    expense_id, amount, category, expense_date, description
):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                UPDATE expenses
                SET amount = ?, category = ?,
                    expense_date = ?, description = ?
                WHERE id = ?
            """, (
                amount, category, expense_date,
                description, expense_id
            ))


# Delete expense
def delete_expense(expense_id):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute(
                "DELETE FROM expenses WHERE id = ?",
                (expense_id,)
            )


# Create budget table
def create_budget_table():
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    month TEXT PRIMARY KEY,
                    amount REAL NOT NULL
                )
            """)


# Set budget
def set_budget(month, amount):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                INSERT OR REPLACE INTO budgets (month, amount)
                VALUES (?, ?)
            """, (month, amount))


# Get budget
def get_budget(month):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "SELECT amount FROM budgets WHERE month = ?",
            (month,)
        )
        result = cursor.fetchone()

        return result[0] if result else 0
