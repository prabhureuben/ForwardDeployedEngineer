# Read invoice records from a JSON file and inspect the 'amount' field of each one.

# The built-in json module converts JSON text to Python objects and back.
import json

# open() returns a file object; 'r' means read-only text mode.
# The 'with' block closes the file automatically when it ends, even if an error occurs.
# Note: the path is relative to the folder you run the script from (the current
# working directory), not to the folder this script lives in.
with open('data/invoices.json', 'r') as file:
    # json.load() reads the whole file and parses it into Python objects:
    #   JSON array  -> list, JSON object -> dict, JSON number -> int/float,
    #   JSON string -> str, true/false -> True/False, null -> None.
    # Here the file holds an array of invoice objects, so 'invoices' is a list of dicts.
    invoices = json.load(file)

    # Go through each invoice (a dict) in the list.
    for invoice in invoices:
       # Look up the value stored under the 'amount' key and print it.
       print(invoice['amount'])
       # Print the Python type of that value. JSON keeps number types, so this shows
       # <class 'int'> or <class 'float'> (or <class 'str'> if the amount was quoted
       # in the file), unlike CSV where every value is read as a string.
       print(type(invoice['amount']))
