

import sqlite3
import hashlib
import secrets
import os

DB_NAME = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "expenses.db"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return sqlite3.connect(DB_NAME)


# ==========================================
# 1. CREATE USER TABLE
# ==========================================


def create_user_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT
        )
    """)

    # Check existing columns
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]

    # Add salt if missing
    if "salt" not in columns:
        cursor.execute("""
            ALTER TABLE users ADD COLUMN salt TEXT
        """)

    # Add password_hash if missing
    if "password_hash" not in columns:
        cursor.execute("""
            ALTER TABLE users ADD COLUMN password_hash TEXT
        """)

    conn.commit()
    conn.close()



# ==========================================
# 2. PASSWORD HASHING
# ==========================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()


# ==========================================
# 3. REGISTER USER
# ==========================================

def register_user(name, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        cursor.execute("""
            INSERT INTO users
            (name, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (
            name,
            email.strip().lower(),
            password_hash,
            salt
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# ==========================================
# 4. LOGIN USER
# ==========================================



def login_user(email, password):

    create_user_table()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, name, password_hash, salt
            FROM users
            WHERE email = ?
        """, (email.strip().lower(),))

        user = cursor.fetchone()

        if not user:
            return None

        user_id, name, stored_hash, salt = user

        # Old accounts may not have a salt.
        if not salt or not stored_hash:
            return None

        entered_hash = hash_password(password, salt)

        if secrets.compare_digest(entered_hash, stored_hash):
            return {
                "id": user_id,
                "name": name
            }

        return None

    finally:
        conn.close()




# ==========================================
# 5. CREATE EXPENSE TABLE
# ==========================================

def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            description TEXT
        )
    """)

    # Add user_id to an older expenses table if needed.

    cursor.execute("PRAGMA table_info(expenses)")
    columns = [row[1] for row in cursor.fetchall()]

    if "user_id" not in columns:
        cursor.execute("""
            ALTER TABLE expenses
            ADD COLUMN user_id INTEGER
        """)

    conn.commit()
    conn.close()


# ==========================================
# 6. ADD EXPENSE
# ==========================================

def add_expense(user_id, amount, category, expense_date, description):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (user_id, amount, category, expense_date, description)
        VALUES (?, ?, ?, ?, ?)
    """, (
        user_id,
        amount,
        category,
        expense_date,
        description
    ))

    conn.commit()
    conn.close()


# ==========================================
# 7. GET USER EXPENSES
# ==========================================

def get_all_expenses(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, category, expense_date, description
        FROM expenses
        WHERE user_id = ?
        ORDER BY expense_date DESC, id DESC
    """, (user_id,))

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================
# 8. UPDATE EXPENSE
# ==========================================

def update_expense(
    user_id,
    expense_id,
    amount,
    category,
    expense_date,
    description
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE expenses
        SET amount = ?,
            category = ?,
            expense_date = ?,
            description = ?
        WHERE id = ? AND user_id = ?
    """, (
        amount,
        category,
        expense_date,
        description,
        expense_id,
        user_id
    ))

    conn.commit()
    conn.close()


# ==========================================
# 9. DELETE EXPENSE
# ==========================================

def delete_expense(user_id, expense_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM expenses
        WHERE id = ? AND user_id = ?
    """, (expense_id, user_id))

    conn.commit()
    conn.close()


# ==========================================
# 10. CREATE BUDGET TABLE
# ==========================================

def create_budget_table():

    conn = get_connection()
    cursor = conn.cursor()

    # Use a new table so each user has a separate budget.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets_v2 (
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL,
            PRIMARY KEY (user_id, month)
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 11. SET MONTHLY BUDGET
# ==========================================

def set_budget(user_id, month, amount):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO budgets_v2 (user_id, month, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, month)
        DO UPDATE SET amount = excluded.amount
    """, (user_id, month, amount))

    conn.commit()
    conn.close()


# ==========================================
# 12. GET MONTHLY BUDGET
# ==========================================

def get_budget(user_id, month):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT amount
        FROM budgets_v2
        WHERE user_id = ? AND month = ?
    """, (user_id, month))

    result = cursor.fetchone()

    conn.close()

    return result[0] if result else 0


# ==========================================
# 13. CREATE BANK IMPORT TABLE
# ==========================================

def create_bank_import_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bank_imports_v2 (
            user_id INTEGER NOT NULL,
            transaction_key TEXT NOT NULL,
            PRIMARY KEY (user_id, transaction_key)
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 14. IMPORT BANK EXPENSE
# ==========================================

def import_bank_expense(
    user_id,
    amount,
    category,
    expense_date,
    description,
    transaction_key
):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO bank_imports_v2
            (user_id, transaction_key)
            VALUES (?, ?)
        """, (user_id, transaction_key))

        cursor.execute("""
            INSERT INTO expenses
            (user_id, amount, category, expense_date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            amount,
            category,
            expense_date,
            description
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:

        conn.rollback()
        return False

    finally:
        conn.close()


# ==========================================
# 15. INITIALIZE DATABASE
# ==========================================

def initialize_database():

    create_user_table()
    create_table()
    create_budget_table()
    create_bank_import_table()
