"""SQLite database setup and connection helpers."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("finance.db")


def get_connection() -> sqlite3.Connection:
    """Create a connection with foreign-key enforcement enabled."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create tables and insert starter account/categories when needed."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                initial_balance REAL NOT NULL DEFAULT 0
                    CHECK (initial_balance >= 0),
                currency TEXT NOT NULL DEFAULT 'UAH',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                type TEXT NOT NULL CHECK (type IN ('income', 'expense'))
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL CHECK (amount > 0),
                description TEXT NOT NULL DEFAULT '',
                transaction_date TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts(id)
                    ON UPDATE CASCADE ON DELETE RESTRICT,
                FOREIGN KEY (category_id) REFERENCES categories(id)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            );
        """)

        conn.execute(
            "INSERT OR IGNORE INTO accounts (name, initial_balance, currency) "
            "VALUES (?, ?, ?)",
            ("Основний рахунок", 0, "UAH"),
        )
        starter_categories = [
            ("Зарплата", "income"),
            ("Подарунки", "income"),
            ("Їжа", "expense"),
            ("Транспорт", "expense"),
            ("Розваги", "expense"),
            ("Комунальні послуги", "expense"),
        ]
        conn.executemany(
            "INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)",
            starter_categories,
        )
