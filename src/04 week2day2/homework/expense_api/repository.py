# repository.py  (Part D - the storekeeper)
# The ONLY file that talks to PostgreSQL. No business rules here: it stores and fetches.
# Every query uses %s placeholders with a tuple - never an f-string.
#
# Each function opens its own connection with "with get_connection() as conn".
# In psycopg 3 that block commits the work (or rolls it back on an error) and then
# closes the connection, so nothing is left open.
#
# Note: amount comes back as a Python Decimal (the column is NUMERIC). FastAPI turns it
# into a normal JSON number, and the chef can compare it with normal numbers.

from database import get_connection

# The columns are listed by name (instead of SELECT *) to document exactly what is returned.


def get_all_expenses() -> list[dict]:
    """Every expense, ordered by id."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, employee, category, amount, status FROM expenses ORDER BY id;")
            return cur.fetchall()


def get_expense(expense_id: int) -> dict | None:
    """One expense as a dict, or None if no row has this id."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            # (expense_id,) - the trailing comma makes a one-item tuple.
            cur.execute("SELECT id, employee, category, amount, status FROM expenses WHERE id = %s;", (expense_id,))
            return cur.fetchone()   # None when nothing matched


def add_expense(expense: dict) -> dict:
    """Insert one expense and return the row exactly as PostgreSQL stored it."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            # RETURNING sends the inserted row back, so fetchone() has a row to read.
            cur.execute(
                "INSERT INTO expenses (id, employee, category, amount, status) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id, employee, category, amount, status;",
                (expense["id"], expense["employee"], expense["category"],
                 expense["amount"], expense["status"]),
            )
            return cur.fetchone()


def delete_expense(expense_id: int) -> bool:
    """True if a row was deleted, False if the id did not exist."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM expenses WHERE id = %s;", (expense_id,))
            # rowcount = how many rows the DELETE removed (0 or 1).
            return cur.rowcount > 0
