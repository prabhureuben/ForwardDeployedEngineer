# Import FastAPI (to build the web API) and HTTPException (to send an error response, such as 404)
from fastapi import FastAPI, HTTPException

# Create the API application object.
# uvicorn finds it by this name: "uvicorn 07_delete_invoice_api:app" -> file 07_delete_invoice_api, variable app
app = FastAPI()

# DELETE endpoint: removes an invoice by its ID
# Decorator: registers the function below to handle HTTP DELETE requests.
# {invoice_id} is a path parameter: the part of the URL after /invoices/ is captured as a value,
# e.g. DELETE http://127.0.0.1:8000/invoices/INV-105  ->  invoice_id = "INV-105"
# A browser address bar can only send GET, so try it at http://127.0.0.1:8000/docs -> DELETE -> "Try it out".
@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: str):
    # 'invoice_id: str' gives FastAPI the type of the value captured from the URL
    # Ask the helper to remove the invoice; it returns True if the invoice existed, False if not
    deleted = delete_from_csv('data/invoices.csv', invoice_id)
    if deleted:
        # Success: FastAPI sends this dictionary back as JSON with status code 200 (OK)
        return {"message": f"Invoice {invoice_id} deleted"}
    # Only reached when nothing was deleted: 'raise' stops the function and
    # FastAPI sends an error response with status code 404 (Not Found) and this detail message
    raise HTTPException(status_code=404, detail="Invoice not found")

# Helper: rewrites the CSV without the deleted invoice
# A CSV file cannot have one line removed in place, so the approach is:
#   1. read every row into memory, leaving out the one to delete
#   2. overwrite the whole file with the rows that were kept
def delete_from_csv(file_path, invoice_id):
    # Import Python's built-in csv module for reading and writing CSV files
    import csv
    invoices = []           # Rows to keep (everything except the deleted invoice)
    invoice_found = False   # Becomes True if a row with this invoice_id is seen

    # Step 1: read all rows. The relative path is resolved from the folder uvicorn was started in.
    with open(file_path, mode='r') as file:
        # DictReader uses the header line as keys and turns each row into a dictionary
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            if row['invoice_id'] != invoice_id:
                invoices.append(row)      # keep this row
            else:
                invoice_found = True      # skip it, so it is deleted

    # Step 2: open in write mode ('w'), which empties the file first, then write the kept rows back.
    # This runs even when the invoice was not found; the file is then rewritten with the same rows.
    # newline='' lets the csv module control line endings, so no blank lines appear between rows.
    with open(file_path, mode='w', newline='') as file:
        # The column order to write in, matching the original header line
        fieldnames = ['invoice_id', 'vendor_name', 'amount', 'status']
        # DictWriter writes dictionaries as CSV lines, placing each value under its matching column
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        # Write the header line first, because mode 'w' erased the old one
        writer.writeheader()
        # Write all the kept rows in one call (writerows = many rows, writerow = one row)
        writer.writerows(invoices)

    # Tell the caller whether the invoice existed (True) or not (False)
    return invoice_found
