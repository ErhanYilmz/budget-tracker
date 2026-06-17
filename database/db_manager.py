"""
Database Manager - Handles all SQLite operations.

This module is the single point of contact between the application and the
SQLite database. All CRUD operations and aggregate queries live here so the
rest of the codebase can stay storage-agnostic.
"""
import sqlite3
from contextlib import contextmanager

from config import DB_FILE, DEFAULT_CATEGORIES


class DatabaseManager:
    """Manages the SQLite database connection and provides CRUD methods."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or DB_FILE

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # Schema
    # ------------------------------------------------------------------
    def initialize(self) -> None:
        """Create tables (if missing) and seed default categories on first run."""
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS categories (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    name       TEXT NOT NULL UNIQUE,
                    type       TEXT NOT NULL CHECK(type IN ('income','expense')),
                    color      TEXT DEFAULT '#888888',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS transactions (
                    id               INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_id      INTEGER NOT NULL,
                    amount           REAL NOT NULL CHECK(amount > 0),
                    description      TEXT,
                    transaction_date DATE NOT NULL,
                    created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                );

                CREATE TABLE IF NOT EXISTS recurring_transactions (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_id  INTEGER NOT NULL,
                    amount       REAL NOT NULL CHECK(amount > 0),
                    description  TEXT,
                    day_of_month INTEGER NOT NULL CHECK(day_of_month BETWEEN 1 AND 28),
                    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                );

                CREATE INDEX IF NOT EXISTS idx_txn_date ON transactions(transaction_date);
                CREATE INDEX IF NOT EXISTS idx_txn_cat  ON transactions(category_id);
                """
            )
            cur = conn.execute("SELECT COUNT(*) FROM categories")
            if cur.fetchone()[0] == 0:
                conn.executemany(
                    "INSERT INTO categories (name, type, color) VALUES (?, ?, ?)",
                    DEFAULT_CATEGORIES,
                )

    # ------------------------------------------------------------------
    # Transactions
    # ------------------------------------------------------------------
    def add_transaction(self, category_id, amount, description, txn_date):
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO transactions "
                "(category_id, amount, description, transaction_date) "
                "VALUES (?, ?, ?, ?)",
                (category_id, amount, description, txn_date),
            )
            return cur.lastrowid

    def update_transaction(self, txn_id, category_id, amount, description, txn_date):
        with self._connect() as conn:
            conn.execute(
                "UPDATE transactions SET category_id=?, amount=?, description=?, "
                "transaction_date=? WHERE id=?",
                (category_id, amount, description, txn_date, txn_id),
            )

    def delete_transaction(self, txn_id):
        with self._connect() as conn:
            conn.execute("DELETE FROM transactions WHERE id=?", (txn_id,))

    def get_transactions(self, year=None, month=None, category_id=None, search=None):
        query = (
            "SELECT t.id, t.amount, t.description, t.transaction_date, "
            "       c.id AS category_id, c.name AS category_name, "
            "       c.type AS category_type, c.color "
            "FROM transactions t "
            "JOIN categories c ON t.category_id = c.id "
            "WHERE 1=1"
        )
        params: list = []
        if year is not None:
            query += " AND strftime('%Y', t.transaction_date) = ?"
            params.append(str(year))
        if month is not None:
            query += " AND strftime('%m', t.transaction_date) = ?"
            params.append(f"{month:02d}")
        if category_id is not None:
            query += " AND t.category_id = ?"
            params.append(category_id)
        if search:
            query += " AND (t.description LIKE ? OR c.name LIKE ?)"
            like = f"%{search}%"
            params.extend([like, like])
        query += " ORDER BY t.transaction_date DESC, t.id DESC"

        with self._connect() as conn:
            return [dict(r) for r in conn.execute(query, params)]

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------
    def get_categories(self, type_filter=None):
        query = "SELECT * FROM categories"
        params: list = []
        if type_filter:
            query += " WHERE type = ?"
            params.append(type_filter)
        query += " ORDER BY type, name"
        with self._connect() as conn:
            return [dict(r) for r in conn.execute(query, params)]

    def add_category(self, name, type_, color="#888888"):
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO categories (name, type, color) VALUES (?, ?, ?)",
                (name, type_, color),
            )
            return cur.lastrowid

    def delete_category(self, category_id):
        with self._connect() as conn:
            cnt = conn.execute(
                "SELECT COUNT(*) FROM transactions WHERE category_id=?",
                (category_id,),
            ).fetchone()[0]
            if cnt > 0:
                raise ValueError(
                    "Bu kategoriye ait işlemler var. Önce işlemleri silin "
                    "veya başka bir kategoriye taşıyın."
                )
            conn.execute("DELETE FROM categories WHERE id=?", (category_id,))

    # ------------------------------------------------------------------
    # Aggregates / Statistics
    # ------------------------------------------------------------------
    def get_monthly_summary(self, year, month):
        """Return {'income': total, 'expense': total} for a given month."""
        with self._connect() as conn:
            cur = conn.execute(
                "SELECT c.type, COALESCE(SUM(t.amount), 0) AS total "
                "FROM transactions t "
                "JOIN categories c ON t.category_id = c.id "
                "WHERE strftime('%Y-%m', t.transaction_date) = ? "
                "GROUP BY c.type",
                (f"{year}-{month:02d}",),
            )
            result = {"income": 0.0, "expense": 0.0}
            for row in cur:
                result[row["type"]] = row["total"]
            return result

    def get_category_breakdown(self, year, month, type_="expense"):
        """Return per-category totals for a given month and type."""
        with self._connect() as conn:
            cur = conn.execute(
                "SELECT c.name, c.color, COALESCE(SUM(t.amount), 0) AS total "
                "FROM transactions t "
                "JOIN categories c ON t.category_id = c.id "
                "WHERE strftime('%Y-%m', t.transaction_date) = ? AND c.type = ? "
                "GROUP BY c.id "
                "ORDER BY total DESC",
                (f"{year}-{month:02d}", type_),
            )
            return [dict(r) for r in cur]

    # ------------------------------------------------------------------
    # Recurring Transactions
    # ------------------------------------------------------------------
    def add_recurring_transaction(self, category_id, amount, description, day_of_month):
        """Save a new recurring transaction definition."""
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO recurring_transactions "
                "(category_id, amount, description, day_of_month) VALUES (?, ?, ?, ?)",
                (category_id, amount, description, day_of_month),
            )
            return cur.lastrowid

    def update_recurring_transaction(self, rec_id, category_id, amount, description, day_of_month):
        """Update an existing recurring transaction definition."""
        with self._connect() as conn:
            conn.execute(
                "UPDATE recurring_transactions SET category_id=?, amount=?, "
                "description=?, day_of_month=? WHERE id=?",
                (category_id, amount, description, day_of_month, rec_id),
            )

    def delete_recurring_transaction(self, rec_id):
        """Delete a recurring transaction definition."""
        with self._connect() as conn:
            conn.execute("DELETE FROM recurring_transactions WHERE id=?", (rec_id,))

    def get_recurring_transactions(self):
        """Return all recurring transaction definitions with category info."""
        with self._connect() as conn:
            cur = conn.execute(
                "SELECT r.id, r.amount, r.description, r.day_of_month, "
                "       c.id AS category_id, c.name AS category_name, "
                "       c.type AS category_type, c.color "
                "FROM recurring_transactions r "
                "JOIN categories c ON r.category_id = c.id "
                "ORDER BY r.day_of_month, r.id",
            )
            return [dict(row) for row in cur]



