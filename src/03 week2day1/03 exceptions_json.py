# Read invoice records from a JSON file and try to add 1000 to each invoice's
# 'amount', to observe the TypeError raised when a string is added to a number.

# The built-in json module converts JSON text to Python objects and back.
import json

# open() returns a file object; 'r' means read-only text mode.
# The 'with' block closes the file automatically when it ends, even if an error occurs.
# Note: the path is relative to the folder you run the script from (the current
# working directory), not to the folder this script lives in.
with open('data/invoices_address.json', 'r') as file:
    # json.load() parses the whole file into Python objects. The file holds an
    # array of invoice objects, so 'invoices' is a list of dicts.
    # Each invoice has a nested 'address' object, which becomes a dict inside a dict:
    #   {"invoice_id": "INV-101", ..., "address": {"street": "123 Main St", "city": ...}}
    invoices = json.load(file)

    # Go through each invoice (a dict) in the list.
    for invoice in invoices:
       # Here we deliberately observe a TypeError, which Python raises when an
       # operation is used on values of types that don't support it together.
       # In the JSON the amount is written in quotes ("amount": "85000"), so
       # json.load() gives us the string '85000', not the number 85000.
       # For strings, + means "join text", and Python won't join a str with an int,
       # so this line fails on the first invoice with:
       #   TypeError: can only concatenate str (not "int") to str
       # To do real arithmetic, convert first, e.g. int(invoice['amount']) + 1000
       # (note INV-103 has an empty amount "", which int() can't convert either).
         print(invoice['amount']+1000)
