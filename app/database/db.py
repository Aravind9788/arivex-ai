import sqlite3
import os

DB_PATH = "app/database/rag.db"

def get_connection():
    os.makedirs("app/database", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT,
            content TEXT
        )
    """)

    conn.commit()
    conn.close()