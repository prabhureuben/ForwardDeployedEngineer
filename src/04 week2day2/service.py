# service.py
# The SERVICE layer holds the business logic.
#
#   main.py  -->  service.py  -->  repository.py  -->  data/invoices.json
#   (HTTP)        (rules)          (storage)
#                     |
#                 models.py  (the Invoice shape)
#
# Its three jobs:
#   1. CONVERT data between the two other layers:
#        main.py works with Pydantic objects     -> Invoice(invoice_id="INV-101", ...)
#        repository.py works with plain dicts    -> {"invoice_id": "INV-101", ...}
#   2. APPLY business rules, e.g. "invoice ids must be unique".
#   3. REPORT the outcome with simple return values (an Invoice, None, True / False).
#
# It does not know about HTTP status codes: it returns None / False and lets
# main.py decide which HTTP error to send (404, 409, ...).
# It does not know about files either: only repository.py does.
# Because of this, the same service could be reused by a command-line tool or a test,
# not only by the web API.

# Import the whole module so calls read as repository.xxx(),
# making it clear that the work is handed down to the storage layer.
import repository

# Invoice       -> the full invoice shape (used for reading and creating)
# InvoiceUpdate -> the fields a PUT request may change (no invoice_id)
from models import Invoice, InvoiceUpdate


# ---------- READ ----------

# ": str" is a TYPE HINT: it documents that invoice_id should be a string.
# Python does not enforce it, but editors use it for autocomplete and warnings.
def get_invoice(invoice_id: str):
    # repository returns a dictionary, or None if no invoice has this id.
    invoice_data = repository.read_invoice(invoice_id)
    if invoice_data is None:
        return None   # main.py turns this into a 404 Not Found
    # ** unpacks the dictionary into keyword arguments:
    # Invoice(**{"invoice_id": "INV-101", ...}) is the same as Invoice(invoice_id="INV-101", ...)
    # Creating the Invoice also VALIDATES the data and converts types,
    # e.g. the string "85000" from the JSON file becomes the float 85000.0.
    return Invoice(**invoice_data)


def get_all_invoices():
    # A list of dictionaries, one per invoice in the JSON file.
    invoices_data = repository.read_all_invoices()
    # List comprehension: build an Invoice object for each dictionary in the list.
    # Same as:
    #   result = []
    #   for invoice in invoices_data:
    #       result.append(Invoice(**invoice))
    #   return result
    # We do NOT wrap this in try/except: if the data file is broken, we want
    # a clear error (500) instead of silently returning an empty list.
    return [Invoice(**invoice) for invoice in invoices_data]


# ---------- CREATE ----------

# "invoice" arrives already validated: FastAPI built it from the request body in main.py.
def create_invoice(invoice: Invoice):
    # Business rule: two invoices cannot share the same id.
    # Look the id up first; if something comes back, it is already taken.
    if repository.read_invoice(invoice.invoice_id) is not None:
        return None   # main.py turns this into a 409 Conflict

    # model_dump() converts the Pydantic object back into a plain dictionary
    # so the repository can save it as JSON.
    #   Invoice(invoice_id="INV-106", ...).model_dump() -> {"invoice_id": "INV-106", ...}
    repository.write_invoice(invoice.model_dump())

    # Return the saved invoice so main.py can send it back to the client.
    return invoice


# ---------- UPDATE ----------

def update_invoice(invoice_id: str, changes: InvoiceUpdate):
    # Combine the id from the URL with the new field values from the request body.
    # changes.model_dump() -> {"vendor_name": ..., "amount": ..., "status": ...}
    # so this line is the same as:
    #   Invoice(invoice_id=invoice_id, vendor_name=..., amount=..., status=...)
    # The id always comes from the URL, so a request body can never change it.
    updated = Invoice(invoice_id=invoice_id, **changes.model_dump())

    # repository returns True if it found and replaced the invoice, False otherwise.
    was_updated = repository.update_invoice(invoice_id, updated.model_dump())
    if not was_updated:
        return None   # main.py turns this into a 404 Not Found

    # Return the new version so main.py can send it back to the client.
    return updated


# ---------- DELETE ----------

def delete_invoice(invoice_id: str):
    # No conversion or rules needed here, so the call is passed straight to the repository.
    # Returns True if something was deleted, False if the id did not exist
    # (main.py turns False into a 404 Not Found).
    return repository.delete_invoice(invoice_id)
