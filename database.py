import sqlite3
import os

os.makedirs("data", exist_ok=True)

DB_PATH = "data/expenses.db"


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    return conn


def create_table():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        date TEXT NOT NULL,

        category TEXT NOT NULL,

        description TEXT,

        amount REAL NOT NULL

    )
    """)

    conn.commit()
    conn.close()


def add_expense(date, category, description, amount):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO expenses(date, category, description, amount)
    VALUES(?,?,?,?)
    """, (date, category, description, amount))

    conn.commit()
    conn.close()


create_table()


def show_expenses():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_expenses():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM expenses
    ORDER BY date DESC
    """)

    expenses = cursor.fetchall()

    conn.close()

    return expenses

def get_total_expense():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT SUM(amount)
    FROM expenses
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total if total else 0


def get_total_transactions():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM expenses
    """)

    count = cursor.fetchone()[0]

    conn.close()

    return count


def get_highest_category():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT category,
           SUM(amount) as total

    FROM expenses

    GROUP BY category

    ORDER BY total DESC

    LIMIT 1
    """)

    row = cursor.fetchone()

    conn.close()

    if row:
        return row[0]

    return "None"

def get_category_summary():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT category, SUM(amount)
    FROM expenses
    GROUP BY category
    ORDER BY SUM(amount) DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


def delete_expense(expense_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM expenses
    WHERE id = ?
    """, (expense_id,))

    conn.commit()
    conn.close()


def update_expense(expense_id, date, category, description, amount):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE expenses
    SET
        date = ?,
        category = ?,
        description = ?,
        amount = ?
    WHERE id = ?
    """, (date, category, description, amount, expense_id))

    conn.commit()
    conn.close()


def get_monthly_expenses():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        substr(date,1,7) AS month,
        SUM(amount)

    FROM expenses

    GROUP BY month

    ORDER BY month
    """)

    data = cursor.fetchall()

    conn.close()

    return data


def filter_expenses(category=None, search=None):

    conn = connect_db()
    cursor = conn.cursor()

    query = """
    SELECT *
    FROM expenses
    WHERE 1=1
    """

    params = []

    if category and category != "All":
        query += " AND category = ?"
        params.append(category)

    if search:
        query += " AND description LIKE ?"
        params.append(f"%{search}%")

    query += " ORDER BY date DESC"

    cursor.execute(query, params)

    rows = cursor.fetchall()

    conn.close()

    return rows