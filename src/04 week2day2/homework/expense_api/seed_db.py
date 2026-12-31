# seed_db.py  (Part D)
# Copies the clean records from data/expenses.json into the PostgreSQL expenses table.
#
#   data/expenses.json  -->  seed_db.py  -->  expenses table
#
# Run it AFTER load_csv.py:   python seed_db.py
# Safe to run again: it empties the table first, so it never creates duplicates.
# (This also removes anything added through the API, resetting the table to the 13 rows.)

import json
from pathlib import Path

from database import get_connection

JSON_FILE = Path(__file__).parent / "data" / "expenses.json"


def main() -> None:
    with open(JSON_FILE, encoding="utf-8") as f:
        expenses = json.load(f)

    # One "with" block = one transaction: the DELETE and all INSERTs are saved together
    # at the end. If any INSERT fails, everything is rolled back and the old data stays.
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM expenses;")

            for expense in expenses:
                # %s placeholders: psycopg sends the values separately from the SQL,
                # so a value can never be run as SQL (no SQL injection).
                # None (employee of id 7) is stored as NULL.
                cur.execute(
                    "INSERT INTO expenses (id, employee, category, amount, status) "
                    "VALUES (%s, %s, %s, %s, %s);",
                    (expense["id"], expense["employee"], expense["category"],
                     expense["amount"], expense["status"]),
                )

            cur.execute("SELECT COUNT(*) AS count FROM expenses;")
            # With dict_row, the row is a dict, so the column is read by its name.
            count = cur.fetchone()["count"]

    print(f"Seeded {len(expenses)} expenses. The table now holds {count} rows.")


if __name__ == "__main__":
    main()
