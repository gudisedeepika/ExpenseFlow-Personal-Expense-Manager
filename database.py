import os
import psycopg2
from psycopg2.extras import DictCursor
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


class DatabaseConnection:
    def __init__(self):
        self.connection = psycopg2.connect(
            DATABASE_URL,
            cursor_factory=DictCursor
        )

    def execute(self, query, params=None):
        cursor = self.connection.cursor()
        cursor.execute(query, params or ())
        return cursor

    def commit(self):
        self.connection.commit()

    def close(self):
        self.connection.close()


def get_db_connection():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is missing from .env file")

    return DatabaseConnection()


def create_tables():
    conn = get_db_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY,
                username TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT REFERENCES users(id),
                amount DOUBLE PRECISION NOT NULL,
                category TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                description TEXT,
                date TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT UNIQUE REFERENCES users(id),
                monthly_limit DOUBLE PRECISION NOT NULL
            )
        """)

        conn.commit()
        print("PostgreSQL tables created successfully!")

    finally:
        conn.close()


if __name__ == "__main__":
    create_tables()

    conn = get_db_connection()

    tables = conn.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """).fetchall()

    print("Tables in Neon database:")

    for table in tables:
        print(table["table_name"])

    conn.close()