# repository.py
# The REPOSITORY layer is the only code that touches the storage (here, a JSON file).
#
#   main.py  -->  service.py  -->  repository.py  -->  data/invoices.json
#   (HTTP)        (rules)          (storage)            (the actual data)
#
# It works with plain Python dictionaries and knows nothing about HTTP or Pydantic.
# If we later swap the JSON file for a database (e.g. the PostgreSQL "invoices" table),
# only this file needs to change: the function names and return values stay the same,
# so service.py and main.py keep working untouched.
#
# The approach used here is simple: every operation reads the WHOLE file into memory,
# changes the Python list, and writes the WHOLE file back. That is fine for a small
# learning project, but slow for large data, and two requests writing at the same
# moment could overwrite each other. A database solves both problems.

import json               # converts between JSON text and Python lists / dictionaries
from pathlib import Path  # builds file paths that work on Windows, Mac and Linux

# Build the path from THIS file's location instead of using "data/invoices.json".
# A plain relative path is looked up from the folder uvicorn was STARTED in,
# which breaks if you start it from somewhere else.
# Path(__file__).parent -> the folder containing repository.py
# The "/" operator on a Path joins folder and file names (it is not division here).
# UPPER_CASE name = a Python convention for a constant: a value that should not change.
DATA_FILE = Path(__file__).parent / "data" / "invoices.json"


# ---------- helpers ----------

def _save_all(invoices):
    # Overwrite the whole file with the given list.
    # "w" = write mode: the file is emptied first, then the new content is written.
    # "with open(...) as f" closes the file automatically, even if an error happens.
    # json.dump converts the Python list to JSON text and writes it into the file.
    # indent=4 keeps the file readable for humans (one field per line).
    # The leading underscore is a Python convention meaning "internal helper":
    # only this file should call it, not service.py.
    with open(DATA_FILE, "w") as f:
        json.dump(invoices, f, indent=4)


# ---------- READ ----------

def read_all_invoices():
    # Open the file in read mode (the default when no mode is given).
    # json.load turns the JSON text into a Python list of dictionaries:
    #   [{"invoice_id": "INV-101", "vendor_name": "ABC Ltd", ...}, ...]
    # The values come back exactly as stored: "85000" stays a STRING here.
    # Converting types is the job of the Invoice model, used in service.py.
    with open(DATA_FILE) as f:
        return json.load(f)


def read_invoice(invoice_id):
    # Loop through all invoices and return the first one whose id matches.
    # "return" inside the loop ends the function immediately,
    # so the loop stops as soon as the invoice is found.
    for invoice in read_all_invoices():
        if invoice["invoice_id"] == invoice_id:
            return invoice
    # The loop finished without a match - return None so the caller can decide
    # what to do (service.py returns None, and main.py sends a 404).
    return None


# ---------- CREATE ----------

def write_invoice(invoice):
    # invoice is a dictionary. Read the current list, add the new invoice
    # to the END of it with append(), and save the whole list back.
    # This function does not check for duplicate ids: that business rule
    # is checked in service.py before this function is called.
    invoices = read_all_invoices()
    invoices.append(invoice)
    _save_all(invoices)


# ---------- UPDATE ----------

def update_invoice(invoice_id, updated_invoice):
    # enumerate gives us the position (i) as well as the item,
    # so we can replace the item at that position:
    #   i = 0, invoice = {"invoice_id": "INV-101", ...}
    #   i = 1, invoice = {"invoice_id": "INV-102", ...}
    invoices = read_all_invoices()
    for i, invoice in enumerate(invoices):
        if invoice["invoice_id"] == invoice_id:
            # Replace the old dictionary with the new one, keeping its position in the list.
            invoices[i] = updated_invoice
            _save_all(invoices)
            return True   # tell the caller the update happened
    # The loop finished without a match, so nothing was saved.
    return False          # invoice_id was not found


# ---------- DELETE ----------

def delete_invoice(invoice_id):
    # A list comprehension builds a NEW list that keeps every invoice
    # EXCEPT the one to delete (the "if" filters it out). Same as:
    #   invoices_new = []
    #   for inv in invoices_old:
    #       if inv["invoice_id"] != invoice_id:
    #           invoices_new.append(inv)
    invoices_old = read_all_invoices()
    invoices_new = [inv for inv in invoices_old if inv["invoice_id"] != invoice_id]

    # If the lists are the same length, nothing was removed -> id not found.
    # Return early WITHOUT rewriting the file, since nothing changed.
    if len(invoices_new) == len(invoices_old):
        return False

    # Save the shorter list: the deleted invoice is no longer in the file.
    _save_all(invoices_new)
    return True
