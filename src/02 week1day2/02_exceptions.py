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

# Initialize a variable to hold the running total of amounts.
# Note: 'sum' is also the name of a built-in Python function; this line hides it for the rest of the script.
sum = 0

# Loop through the list returned by readcsv; 'row' holds one invoice dictionary on each pass
for row in data:

    # 'try' runs code that might fail. If an error happens inside it,
    # Python jumps to the matching 'except' block instead of crashing the program.
    try:
        sum += float(row['amount'])  # Convert the string to a float and add it to the running total

    # ValueError is raised when float() gets text that is not a number,
    # e.g. an empty string '' (like INV-103) or a word like 'PAID'.
    except ValueError:
        # Report the bad row and carry on with the next row; this row is not added to the total
        print(f"Invalid amount value: {row['amount']} in row: {row}")

# Not indented, so this runs once, after the loop has finished: prints the final total
print(f"Total: {sum}")
