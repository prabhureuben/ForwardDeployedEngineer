# Import Python's built-in csv module for reading and writing CSV files
import csv

# Relative path to the CSV file. It is resolved from the folder you run the command in,
# so run this script from the week1day2 folder:  python ".\01 classroomactivity.py"
CSV_PATH = 'data/invoices.csv'


# ---------------------------------------------------------------------------
# Activity 1: read from csv (relative path) and print all the records
# ---------------------------------------------------------------------------
def print_all_records(file_path):
    # Open the file in read mode; 'with' closes it automatically when done
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        # DictReader turns each line into a dictionary, using the header line as keys
        reader = csv.DictReader(csvfile)
        # Print every record, one per line
        for row in reader:
            print(row)


# ---------------------------------------------------------------------------
# Activity 2: sum the amount of records with amount > 50000
#             and a vendor name containing the character 's'
# ---------------------------------------------------------------------------
def sum_filtered_amounts(file_path):
    total = 0  # Running total of the matching amounts

    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # float() raises ValueError for blank ('') or non-numeric values like 'PAID'
            try:
                amount = float(row['amount'])
            except ValueError:
                print(f"Skipping invalid amount '{row['amount']}' in row: {row}")
                continue  # Skip this row and move on to the next one

            # .lower() makes the check case-insensitive, so both 's' and 'S' match
            if amount > 50000 and 's' in row['vendor_name'].lower():
                total += amount

    # Send the total back to the caller instead of printing it here
    return total


# ---------------------------------------------------------------------------
# Activity 3: read all the values, then append a new record at the end of the csv
# ---------------------------------------------------------------------------
def append_record(file_path, new_record):
    # Step 1: read all the existing values
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        content = csvfile.read()  # The whole file as one string (used for the newline check below)

    # Parse the same text into a list of dictionaries
    existing_rows = list(csv.DictReader(content.splitlines()))
    print(f"Existing records: {len(existing_rows)}")

    # Don't add the same invoice twice if the script is run more than once
    for row in existing_rows:
        if row['invoice_id'] == new_record['invoice_id']:
            print(f"{new_record['invoice_id']} already exists, not appending.")
            return

    # Step 2: open in append mode ('a'), which writes at the end of the file
    with open(file_path, mode='a', newline='', encoding='utf-8') as csvfile:
        # If the last line has no line break, add one first;
        # otherwise the new record would be glued onto the end of the last line
        if content and not content.endswith('\n'):
            csvfile.write('\n')

        # DictWriter writes a dictionary as one CSV line, in the column order given by fieldnames
        writer = csv.DictWriter(csvfile, fieldnames=['invoice_id', 'vendor_name', 'amount', 'status'])
        writer.writerow(new_record)

    print(f"Appended: {new_record}")


# ---------------------------------------------------------------------------
# Run the activities
# ---------------------------------------------------------------------------
print("--- Activity 1: all records ---")
print_all_records(CSV_PATH)

print("\n--- Activity 2: sum of amount > 50000 with 's' in vendor name ---")
result = sum_filtered_amounts(CSV_PATH)
# Print the sum outside the function, as the activity asks
print(f"Sum: {result}")

print("\n--- Activity 3: append a new record ---")
append_record(CSV_PATH, {
    'invoice_id': 'INV-105',
    'vendor_name': 'Sigma Systems',
    'amount': '75000',
    'status': 'PENDING',
})

# Read the file again to show the new record at the end
print("\n--- Records after append ---")
print_all_records(CSV_PATH)
