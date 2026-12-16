
import sqlite3

DB_NAME = "expenses.db"


# ==========================================
# 1. CREATE EXPENSE TABLE
# ==========================================

def create_table():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            description TEXT
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 2. ADD EXPENSE
# ==========================================

def add_expense(amount, category, expense_date, description):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (amount, category, expense_date, description)
        VALUES (?, ?, ?, ?)
    """, (amount, category, expense_date, description))

    conn.commit()
    conn.close()


# ==========================================
# 3. GET ALL EXPENSES
# ==========================================

def get_all_expenses():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, category, expense_date, description
        FROM expenses
        ORDER BY expense_date DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================
# 4. UPDATE EXPENSE
# ==========================================

def update_expense(expense_id, amount, category,
                   expense_date, description):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE expenses
        SET amount = ?,
            category = ?,
            expense_date = ?,
            description = ?
        WHERE id = ?
    """, (amount, category, expense_date,
          description, expense_id))

    conn.commit()
    conn.close()


# ==========================================
# 5. DELETE EXPENSE
# ==========================================

def delete_expense(expense_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM expenses
        WHERE id = ?
    """, (expense_id,))

    conn.commit()
    conn.close()


# ==========================================
# 6. CREATE BUDGET TABLE
# ==========================================

def create_budget_table():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 7. SET MONTHLY BUDGET
# ==========================================

def set_budget(month, amount):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO budgets
        (month, amount)
        VALUES (?, ?)
    """, (month, amount))

    conn.commit()
    conn.close()


# ==========================================
# 8. GET MONTHLY BUDGET
# ==========================================

def get_budget(month):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT amount
        FROM budgets
        WHERE month = ?
    """, (month,))

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return 0


# ==========================================
# 9. CREATE BANK IMPORT TABLE
# ==========================================

def create_bank_import_table():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bank_imports (
            transaction_key TEXT PRIMARY KEY
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# 10. IMPORT BANK STATEMENT EXPENSE
# ==========================================

def import_bank_expense(amount, category, expense_date,
                        description, transaction_key):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO bank_imports (transaction_key)
            VALUES (?)
        """, (transaction_key,))

        cursor.execute("""
            INSERT INTO expenses
            (amount, category, expense_date, description)
            VALUES (?, ?, ?, ?)
        """, (amount, category, expense_date, description))

        conn.commit()

        return True

    except sqlite3.IntegrityError:

        conn.rollback()

        return False

    finally:

        conn.close()


# ==========================================
# 11. INITIALIZE ALL TABLES
# ==========================================

def initialize_database():

    create_table()
    create_budget_table()
    create_bank_import_table()

# BANK STATEMENT IMPORT TABLE

def create_bank_import_table():

    conn = sqlite3.connect(DB_NAME)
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


# IMPORT BANK EXPENSE

def import_bank_expense(
    user_id,
    amount,
    category,
    expense_date,
    description,
    transaction_key
):

    conn = sqlite3.connect(DB_NAME)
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
