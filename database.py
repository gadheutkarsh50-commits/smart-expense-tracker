
import sqlite3
import hashlib
import secrets
import hmac
from contextlib import closing

DB_NAME = "expenses.db"


# Safe database connection
def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=10)
    conn.execute("PRAGMA busy_timeout = 10000")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create user and expense tables
def create_table():
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL,
                    category TEXT NOT NULL,
                    expense_date TEXT NOT NULL,
                    description TEXT,
                    user_id INTEGER REFERENCES users(id)
                )
            """)

            # Upgrade an existing expenses table safely
            columns = [
                row[1] for row in
                conn.execute("PRAGMA table_info(expenses)")
            ]

            if "user_id" not in columns:
                conn.execute(
                    "ALTER TABLE expenses ADD COLUMN user_id INTEGER"
                )


# Password hashing
def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return salt.hex() + ":" + password_hash.hex()


# Register a new user
def register_user(name, email, password):
    try:
        password_hash = hash_password(password)

        with closing(get_connection()) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO users (name, email, password_hash)
                    VALUES (?, ?, ?)
                """, (name.strip(), email.strip(), password_hash))

        return True

    except sqlite3.IntegrityError:
        return False


# Verify login
def login_user(email, password):
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            SELECT id, name, password_hash
            FROM users
            WHERE email = ?
        """, (email.strip(),))

        user = cursor.fetchone()

    if not user:
        return None

    try:
        salt_hex, stored_hash = user[2].split(":")
        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            600000
        ).hex()

        if hmac.compare_digest(new_hash, stored_hash):
            return {"id": user[0], "name": user[1]}

    except (ValueError, TypeError):
        return None

    return None


# Add expense
def add_expense(user_id, amount, category, expense_date, description):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                INSERT INTO expenses
                (user_id, amount, category, expense_date, description)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, amount, category, expense_date, description))


# Get expenses of logged-in user only
def get_all_expenses(user_id):
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            SELECT id, amount, category, expense_date, description
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date DESC, id DESC
        """, (user_id,))

        return cursor.fetchall()


# Update expense
def update_expense(
    user_id, expense_id, amount, category, expense_date, description
):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                UPDATE expenses
                SET amount = ?, category = ?,
                    expense_date = ?, description = ?
                WHERE id = ? AND user_id = ?
            """, (
                amount, category, expense_date,
                description, expense_id, user_id
            ))


# Delete expense
def delete_expense(user_id, expense_id):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                DELETE FROM expenses
                WHERE id = ? AND user_id = ?
            """, (expense_id, user_id))


# Create budget table
def create_budget_table():
    with closing(get_connection()) as conn:
        with conn:
            columns = [
                row[1] for row in
                conn.execute("PRAGMA table_info(budgets)")
            ]

            # Preserve the old single-user budget table
            if columns and "user_id" not in columns:
                legacy_name = "budgets_legacy"
                existing = conn.execute("""
                    SELECT name FROM sqlite_master
                    WHERE type = 'table' AND name = ?
                """, (legacy_name,)).fetchone()

                if not existing:
                    conn.execute(
                        "ALTER TABLE budgets RENAME TO budgets_legacy"
                    )
                else:
                    conn.execute(
                        "ALTER TABLE budgets RENAME TO budgets_legacy_2"
                    )

            conn.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    user_id INTEGER NOT NULL,
                    month TEXT NOT NULL,
                    amount REAL NOT NULL,
                    PRIMARY KEY (user_id, month),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)


# Set budget for a particular user
def set_budget(user_id, month, amount):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                INSERT OR REPLACE INTO budgets
                (user_id, month, amount)
                VALUES (?, ?, ?)
            """, (user_id, month, amount))


# Get budget of a particular user
def get_budget(user_id, month):
    with closing(get_connection()) as conn:
        cursor = conn.execute("""
            SELECT amount FROM budgets
            WHERE user_id = ? AND month = ?
        """, (user_id, month))

        result = cursor.fetchone()
        return result[0] if result else 0

