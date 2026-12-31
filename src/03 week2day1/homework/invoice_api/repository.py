# invoice_api/repository.py - the "storekeeper"
# The ONLY file that uses open() or the json module.
# It just reads and writes the store room; it never applies a business rule.

import json
from pathlib import Path

# Build the path from this file's own folder, not the folder you run uvicorn
# from, so the API finds data/invoices.json wherever it's started.
# __file__ is this file's path; .parent is its folder; '/' joins path parts.
DATA_FILE = Path(__file__).parent / "data" / "invoices.json"


def load_invoices() -> list:
    """Read data/invoices.json and return a list of dicts.

    Returns an empty list if the file does not exist yet.
    """
    if not DATA_FILE.exists():
        return []

    # 'with' closes the file automatically, even if an error happens.
    with open(DATA_FILE, "r") as file:
        # json.load turns the JSON array into a Python list of dicts.
        return json.load(file)


def save_invoices(invoices: list) -> None:
    """Write the whole list back to data/invoices.json with indent=2."""
    # Create the data/ folder if it's missing, so the first save can't fail.
    # exist_ok=True means "no error if it already exists".
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    # mode "w" replaces the file's contents with the new list.
    with open(DATA_FILE, "w") as file:
        json.dump(invoices, file, indent=2)
