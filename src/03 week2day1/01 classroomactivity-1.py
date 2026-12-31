# Classroom activity - Week 2 Day 1
#
# 1) Convert the CSV file to JSON, skipping only the last row.
# 2) Read the JSON file (invoices_address.json) in reverse order.
# 3) Change JSON values to a different format (type) and confirm the error
#    each change causes.

import copy               # deepcopy makes a fully independent copy of nested data
import csv                # Standard library module for reading/writing CSV files
import json               # Standard library module for reading/writing JSON
from pathlib import Path  # Object-oriented file paths that work on any OS

# Build paths relative to this script, so it works from any folder.
# __file__ is this script's path; .parent is its folder; '/' joins path parts.
data_dir = Path(__file__).parent / 'data'


# ---------------------------------------------------------------------------
# Task 1: Convert the CSV to JSON, skipping the last row
# ---------------------------------------------------------------------------
print("=== Task 1: CSV -> JSON (last row skipped) ===")

# newline='' is recommended by the csv module so line endings are handled correctly.
with open(data_dir / 'invoices.csv', 'r', newline='') as csv_file:
    # DictReader uses the header line as keys, so each row is a dict like
    # {'invoice_id': 'INV-101', 'vendor_name': 'ABC Ltd', ...}.
    rows = list(csv.DictReader(csv_file))

# Slicing with [:-1] means "from the start up to, but not including, the last item".
# The header is not part of 'rows', so only the last data row (INV-105) is dropped.
rows_without_last = rows[:-1]

# Write to a new file so the existing invoices.json is not overwritten.
# mode 'w' creates the file, or replaces it if it already exists.
output_file = data_dir / 'invoices_skip_last.json'
with open(output_file, 'w') as json_file:
    # json.dump writes the list to the file; indent=4 pretty-prints it.
    json.dump(rows_without_last, json_file, indent=4)

print(f"CSV rows read: {len(rows)}, rows written: {len(rows_without_last)}")
print(f"Skipped row: {rows[-1]['invoice_id']}")  # [-1] is the last item in a list
print(f"Saved to: {output_file.name}\n")


# ---------------------------------------------------------------------------
# Task 2: Read invoices_address.json in reverse order
# ---------------------------------------------------------------------------
print("=== Task 2: invoices_address.json in reverse order ===")

with open(data_dir / 'invoices_address.json', 'r') as file:
    # json.load() turns the JSON array into a list of dicts.
    # Each invoice's 'address' object becomes a nested dict.
    invoices = json.load(file)

# reversed() walks the list from the last item to the first without changing
# the list itself. (invoices[::-1] would also work, but it builds a new list.)
for invoice in reversed(invoices):
    address = invoice['address']  # the nested address dict
    print(f"{invoice['invoice_id']} | {invoice['vendor_name']} | "
          f"amount={invoice['amount']!r} | {address['city']}, {address['state']}")
    # !r prints the value with repr(), so strings show their quotes ('85000').
    # That makes it visible that amounts are stored as text, not numbers.
print()


# ---------------------------------------------------------------------------
# Task 3: Change JSON values to a different format and confirm the error
# ---------------------------------------------------------------------------
print("=== Task 3: change value formats and confirm the errors ===")

# Work on a deep copy so the original 'invoices' list is not modified.
# A plain .copy() would still share the nested 'address' dicts with the original.
test_invoices = copy.deepcopy(invoices)


def show_error(title, action):
    """Run action(); if it raises an error, print the error type and message.

    try/except lets the program catch the error and keep going, instead of
    stopping at the first failure, so every case below gets a chance to run.
    """
    try:
        result = action()
        print(f"[OK]    {title} -> {result!r}")
    except Exception as error:
        # type(error).__name__ gives the error class name, e.g. 'TypeError'.
        print(f"[ERROR] {title} -> {type(error).__name__}: {error}")


# 3a) amount kept as a string ("85000"), then used in arithmetic.
#     str + int is not allowed, so this raises a TypeError.
first = test_invoices[0]
show_error("amount as str + 1000", lambda: first['amount'] + 1000)

# Converting with int() first fixes it, which shows the type was the problem.
show_error("int(amount) + 1000", lambda: int(first['amount']) + 1000)

# 3b) amount is an empty string (INV-103 in the file).
#     int('') cannot be turned into a number, so this raises a ValueError.
third = test_invoices[2]
show_error("int('') for empty amount", lambda: int(third['amount']))

# 3c) amount changed to null (JSON null becomes Python None).
#     None cannot be added to a number, so this raises a TypeError.
first['amount'] = None
show_error("None + 1000", lambda: first['amount'] + 1000)

# 3d) amount changed to a word instead of digits.
#     int('eighty five thousand') is not a valid number -> ValueError.
first['amount'] = "eighty five thousand"
show_error("int('eighty five thousand')", lambda: int(first['amount']))

# 3e) address changed from an object (dict) to a plain string.
#     Indexing a string needs an integer position, not a key name,
#     so address['city'] raises a TypeError.
second = test_invoices[1]
second['address'] = "456 Oak Ave, Gotham, CA 90210"
show_error("address as str, then ['city']", lambda: second['address']['city'])

# 3f) address key renamed, so the original key no longer exists.
#     Looking up a missing key in a dict raises a KeyError.
fourth = test_invoices[3]
fourth['location'] = fourth.pop('address')  # pop removes 'address' and returns it
show_error("missing 'address' key", lambda: fourth['address'])

# 3g) JSON text written in an invalid format.
#     JSON needs double quotes and no trailing commas, so json.loads()
#     raises json.JSONDecodeError (a subclass of ValueError).
bad_json_single_quotes = "{'invoice_id': 'INV-101'}"
show_error("JSON with single quotes", lambda: json.loads(bad_json_single_quotes))

bad_json_trailing_comma = '{"invoice_id": "INV-101",}'
show_error("JSON with trailing comma", lambda: json.loads(bad_json_trailing_comma))

# For comparison: valid JSON with a real number (no quotes) loads as an int,
# so arithmetic works without any conversion.
good_json = '{"invoice_id": "INV-101", "amount": 85000}'
show_error("valid JSON, amount as number + 1000",
           lambda: json.loads(good_json)['amount'] + 1000)
