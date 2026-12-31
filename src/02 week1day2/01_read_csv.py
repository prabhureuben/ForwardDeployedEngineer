# Define a function named readcsv that takes one input: the path of the CSV file to read
def readcsv(file_path):
    """
    Reads a CSV file and returns its content as a list of dictionaries.

    :param file_path: Path to the CSV file.
    :return: List of dictionaries representing the rows in the CSV file.
    """
    # Import Python's built-in csv module (a module, not a class).
    # It provides tools such as DictReader for reading CSV files.
    import csv

    # Create an empty list that will collect every row read from the file
    data = []

    # Open the file for reading:
    #   mode='r'          -> open in read-only mode
    #   newline=''        -> let the csv module handle line endings itself (recommended by Python docs)
    #   encoding='utf-8'  -> read the text as UTF-8 so special characters are decoded correctly
    # 'with' closes the file automatically when the block ends, even if an error occurs.
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        # DictReader uses the first line of the file (the header) as keys,
        # and turns each following line into a dictionary like {'invoice_id': 'INV-101', ...}
        reader = csv.DictReader(csvfile)

        # Loop over the reader; each iteration gives one row as a dictionary
        for row in reader:

            # Keep the row only if its 'amount' value is not empty.
            # An empty string '' (or None) counts as False, so those rows are skipped.
            if(row['amount']):
                #print(row)  # (Turned off) Would print each row as a dictionary while reading
                data.append(row)  # Add the row to the data list

    # Return the full list of row dictionaries to whoever called the function
    return data


# Call the function with the path to the CSV file.
# This relative path is resolved from the folder you run the command in (the current working directory),
# not from the folder this script is in.
readcsv('data/invoices.csv')  # Reads the file, but the returned list is not stored, so the result is thrown away

# Call the function again and store the returned list of row dictionaries in the variable 'data'
data = readcsv('data/invoices.csv')

# (Turned off) Would print the whole list at once on a single line,
# e.g. [{'invoice_id': 'INV-101', ...}, {'invoice_id': 'INV-102', ...}, ...]
#print(data)

# Loop through the list returned by readcsv; 'row' holds one invoice dictionary on each pass
for row in data:
    # (Turned off) Would print each row dictionary on its own line, e.g. {'invoice_id': 'INV-101', ...}
    #print(row)

    # Print only the 'amount' value of each row, looked up by its column name, e.g. 85000
    print(row['amount'])
