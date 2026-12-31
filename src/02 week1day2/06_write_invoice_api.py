# Import the FastAPI class, which is used to build the web API
from fastapi import FastAPI

# Create the API application object.
# uvicorn finds it by this name: "uvicorn 06_write_invoice_api:app" -> file 06_write_invoice_api, variable app
app = FastAPI()

# POST endpoint: receives an invoice and writes it to the CSV file
# Decorator: registers the function below to handle HTTP POST requests to the URL path /invoices.
# POST is used to send new data to the server (GET only reads data).
# You can try it from the browser at http://127.0.0.1:8000/docs -> POST /invoices -> "Try it out".
@app.post("/invoices")
def write_invoice(invoice: dict):
    # 'invoice: dict' tells FastAPI to read the JSON body of the request and turn it into a dictionary,
    # e.g. {"invoice_id": "INV-106", "vendor_name": "Acme", "amount": "60000", "status": "PENDING"}
    # Pass it to the helper below and send the helper's result back to the caller as the response
    return write_to_csv('data/invoices.csv', invoice)

# Helper: appends one invoice to the end of the file
# (It is defined after write_invoice, which is fine: Python only looks it up when a request arrives.)
def write_to_csv(file_path, invoice):
    # Import Python's built-in csv module for writing CSV files
    import csv
    # Open the file in append mode ('a'): new lines are added at the end, existing data is kept.
    # newline='' lets the csv module control line endings, so no blank lines appear between rows.
    # The relative path is resolved from the folder uvicorn was started in, so start it from week1day2.
    with open(file_path, mode='a', newline='') as file:
        # The column order to write in; it must match the header line of the CSV file
        fieldnames = ['invoice_id', 'vendor_name', 'amount', 'status']
        # DictWriter writes a dictionary as one CSV line, placing each value under its matching column
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        # Write the invoice as a new line.
        # A key missing from the invoice is written as an empty value;
        # a key that is not in fieldnames makes DictWriter raise a ValueError (the API returns an error 500).
        writer.writerow(invoice)
    # Return a confirmation message; FastAPI sends it back to the caller as JSON
    return {"message": "Invoice written to CSV file"}
