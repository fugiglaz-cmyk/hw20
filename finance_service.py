"""Business logic and parameterized SQL queries."""
from database import get_connection
from validators import validate_amount, validate_date, validate_text


class FinanceService:
    """Provides operations for accounts, categories and transactions."""

    def list_accounts(self):
        with get_connection() as conn:
            return conn.execute("SELECT * FROM accounts ORDER BY id").fetchall()

    def list_categories(self, category_type=None):
        with get_connection() as conn:
            if category_type:
                return conn.execute(
                    "SELECT * FROM categories WHERE type = ? ORDER BY name",
                    (category_type,),
                ).fetchall()
            return conn.execute(
                "SELECT * FROM categories ORDER BY type, name"
            ).fetchall()

    def add_category(self, name, category_type):
        name = validate_text(name, "назва категорії")
        if category_type not in ("income", "expense"):
            raise ValueError("Тип категорії: income або expense.")
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO categories (name, type) VALUES (?, ?)",
                (name, category_type),
            )

    def add_transaction(self, account_id, category_id, amount,
                        description, transaction_date):
        amount = validate_amount(str(amount))
        transaction_date = validate_date(transaction_date)
        description = description.strip()
        with get_connection() as conn:
            # The context manager commits the whole operation or rolls it back.
            conn.execute(
                """INSERT INTO transactions
                   (account_id, category_id, amount, description, transaction_date)
                   VALUES (?, ?, ?, ?, ?)""",
                (account_id, category_id, amount, description, transaction_date),
            )

    def get_transactions(self, category_id=None, date_from=None, date_to=None):
        query = """
            SELECT t.id, t.amount, t.description, t.transaction_date,
                   c.name AS category, c.type, a.name AS account
            FROM transactions AS t
            INNER JOIN categories AS c ON c.id = t.category_id
            INNER JOIN accounts AS a ON a.id = t.account_id
            WHERE 1 = 1
        """
        params = []
        if category_id is not None:
            query += " AND t.category_id = ?"
            params.append(category_id)
        if date_from:
            query += " AND t.transaction_date >= ?"
            params.append(validate_date(date_from))
        if date_to:
            query += " AND t.transaction_date <= ?"
            params.append(validate_date(date_to))
        query += " ORDER BY t.transaction_date DESC, t.id DESC"
        with get_connection() as conn:
            return conn.execute(query, params).fetchall()

    def update_transaction(self, transaction_id, account_id, category_id,
                           amount, description, transaction_date):
        amount = validate_amount(str(amount))
        transaction_date = validate_date(transaction_date)
        with get_connection() as conn:
            cursor = conn.execute(
                """UPDATE transactions
                   SET account_id = ?, category_id = ?, amount = ?,
                       description = ?, transaction_date = ?
                   WHERE id = ?""",
                (account_id, category_id, amount, description.strip(),
                 transaction_date, transaction_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Транзакцію з таким ID не знайдено.")

    def delete_transaction(self, transaction_id):
        with get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM transactions WHERE id = ?", (transaction_id,)
            )
            if cursor.rowcount == 0:
                raise ValueError("Транзакцію з таким ID не знайдено.")

    def totals(self):
        """Return income, expenses and current balance."""
        with get_connection() as conn:
            row = conn.execute("""
                SELECT
                    COALESCE(SUM(CASE WHEN c.type = 'income'
                                      THEN t.amount ELSE 0 END), 0) AS income,
                    COALESCE(SUM(CASE WHEN c.type = 'expense'
                                      THEN t.amount ELSE 0 END), 0) AS expenses
                FROM transactions AS t
                INNER JOIN categories AS c ON c.id = t.category_id
            """).fetchone()
            initial = conn.execute(
                "SELECT COALESCE(SUM(initial_balance), 0) FROM accounts"
            ).fetchone()[0]
            return {
                "income": row["income"],
                "expenses": row["expenses"],
                "balance": initial + row["income"] - row["expenses"],
            }

    def expenses_by_category(self):
        with get_connection() as conn:
            return conn.execute("""
                SELECT c.name, SUM(t.amount) AS total_expenses
                FROM transactions AS t
                INNER JOIN categories AS c ON c.id = t.category_id
                WHERE c.type = 'expense'
                GROUP BY c.id, c.name
                HAVING SUM(t.amount) > 0
                ORDER BY total_expenses DESC
            """).fetchall()

    def transaction_counts(self):
        """LEFT JOIN also returns categories that have no transactions."""
        with get_connection() as conn:
            return conn.execute("""
                SELECT c.name, COUNT(t.id) AS transactions_count
                FROM categories AS c
                LEFT JOIN transactions AS t ON c.id = t.category_id
                GROUP BY c.id, c.name
                ORDER BY c.name
            """).fetchall()
