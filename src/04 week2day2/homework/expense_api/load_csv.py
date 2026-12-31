# load_csv.py  (Part A)
# Reads data/expenses.csv, cleans it, and writes data/expenses.json.
#
#   expenses.csv  -->  load_csv.py  -->  data/expenses.json  -->  seed_db.py  -->  PostgreSQL
#
# Cleaning rules:
#   - id must convert to int and amount to float, otherwise the row is skipped
#   - amount must be greater than 0, otherwise the row is skipped
#   - a repeated id is skipped (the FIRST row with that id is kept)
#   - an empty employee becomes None (null in JSON) - the row is KEPT;
#     the chef (service.py) marks it INVALID later
#   - every loaded row gets "status": "PENDING"
#
# Run it with:  python load_csv.py
# Expected output:  Loaded 13, skipped 3 (ids 9, 10, 5)

import csv
import json
from pathlib import Path

# Paths are built from this file's folder, so the script works from any working directory.
DATA_DIR = Path(__file__).parent / "data"
CSV_FILE = DATA_DIR / "expenses.csv"
JSON_FILE = DATA_DIR / "expenses.json"


def load_expenses(csv_path: Path) -> tuple[list[dict], list[str]]:
    """Read the CSV and return (clean records, ids of skipped rows)."""
    loaded: list[dict] = []
    skipped: list[str] = []
    seen_ids: set[int] = set()   # a set gives a fast "have we seen this id?" check

    # newline="" is what the csv module expects; encoding avoids surprises on Windows.
    with open(csv_path, newline="", encoding="utf-8") as f:
        # DictReader uses the header line (id,employee,category,amount) as keys,
        # so each row is a dict: {"id": "1", "employee": "Asha Raman", ...}
        # Every value is a STRING at this point.
        for row in csv.DictReader(f):

            # Rule 1: id -> int and amount -> float, or skip the row.
            # float("abc") raises ValueError, which is caught here (row 9).
            try:
                expense_id = int(row["id"])
                amount = float(row["amount"])
            except ValueError:
                skipped.append(row["id"])
                continue   # "continue" jumps straight to the next row

            # Rule 2: amount must be positive (row 10 has -250).
            if amount <= 0:
                skipped.append(row["id"])
                continue

            # Rule 3: keep only the FIRST row for each id (id 5 appears twice).
            if expense_id in seen_ids:
                skipped.append(row["id"])
                continue
            seen_ids.add(expense_id)

            # Rule 4: an empty employee becomes None - but the row is NOT skipped.
            # .strip() removes spaces, so "   " also counts as empty.
            # "x or None" gives None when x is an empty string.
            employee = row["employee"].strip() or None

            loaded.append({
                "id": expense_id,
                "employee": employee,
                "category": row["category"].strip(),
                "amount": amount,
                "status": "PENDING",   # Rule 5: every loaded row starts as PENDING
            })

    return loaded, skipped


def main() -> None:
    expenses, skipped = load_expenses(CSV_FILE)

    # json.dump writes the list as JSON text. None is written as null.
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2)

    # ", ".join(...) turns ["9", "10", "5"] into "9, 10, 5"
    print(f"Loaded {len(expenses)}, skipped {len(skipped)} (ids {', '.join(skipped)})")


# This block runs only when the file is run directly (python load_csv.py),
# not when another file imports it.
if __name__ == "__main__":
    main()
