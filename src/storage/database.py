import sqlite3
from pathlib import Path

DB_PATH = Path("data/processed/expense_tracker.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_transactions_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            merchant TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT,
            source_file TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def save_transactions(df):
    conn = get_connection()

    df.to_sql(
        "transactions",
        conn,
        if_exists="replace",
        index=False,
    )

    conn.close()
