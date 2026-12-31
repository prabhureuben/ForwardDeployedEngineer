# Write JSON data from a CSV file
#
# Reads every row of a CSV file and saves the rows as a JSON list,
# where each row becomes a JSON object keyed by the CSV column headers.

import csv                # Standard library module for reading/writing CSV files
import json               # Standard library module for reading/writing JSON
from pathlib import Path  # Object-oriented file paths that work on any OS


def write_json_from_csv(csv_file, json_file):
    """Convert csv_file into a JSON array and save it to json_file."""

    # Read CSV file
    # newline='' is recommended by the csv module so line endings are handled correctly.
    with open(csv_file, mode='r', newline='') as csvfile:
        # DictReader uses the first line (the header) as keys,
        # so each row comes back as a dict like {'column_name': 'value', ...}.
        reader = csv.DictReader(csvfile)
        # Collect all rows into a list of dicts — this maps directly to a JSON array of objects.
        data = [row for row in reader]

    # Write JSON file
    # mode='w' creates the file, or overwrites it if it already exists.
    with open(json_file, mode='w') as jsonfile:
        # json.dump writes the Python list straight to the file;
        # indent=4 pretty-prints it so it's easy for humans to read.
        json.dump(data, jsonfile, indent=4)


# Build paths relative to this script, so it works from any folder
# __file__ is this script's path; .parent is its folder; '/' joins path parts.
data_dir = Path(__file__).parent / 'data'

# Convert data/invoices.csv into data/invoices.json
write_json_from_csv(data_dir / 'invoices.csv', data_dir / 'invoices.json')
