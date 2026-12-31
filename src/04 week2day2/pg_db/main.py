# main.py
# The API layer: it defines the URLs (endpoints) and translates between HTTP and the service layer.
#
# How a request travels through the project:
#
#   Browser / Postman / Swagger
#          |  HTTP request (e.g. GET /invoices/INV-101)
#          v
#   main.py        -> picks the endpoint, validates input, chooses the HTTP status code
#          v
#   service.py     -> business rules (e.g. "invoice ids must be unique")
#          v
#   repository.py  -> reads / writes the storage
#          v
#   data/invoices.json
#
# main.py never touches the JSON file directly, and service.py never deals with HTTP.
# Keeping each layer to one job makes the code easier to change and test.
#
# Run it from THIS folder (the module name is "main", so uvicorn must be able to find main.py):
#   cd "src\04 week2day2"
#   uvicorn main:app --reload
#     main    -> the file main.py
#     app     -> the FastAPI object created below
#     --reload -> restart the server automatically when you save a file
# Then open http://127.0.0.1:8000/docs to try every endpoint in the browser (Swagger UI).
#
# Endpoints (HTTP method + URL = one endpoint):
#   GET    /invoices               -> list all invoices
#   GET    /invoices/{invoice_id}  -> get one invoice
#   POST   /invoices               -> create an invoice
#   PUT    /invoices/{invoice_id}  -> replace an invoice's details
#   DELETE /invoices/{invoice_id}  -> delete an invoice

# FastAPI      -> the class that creates the web application
# HTTPException -> used to send an error response (404, 409, ...) back to the client
from fastapi import FastAPI, HTTPException

# CORSMiddleware -> lets a web page served from another address call this API from the browser
from fastapi.middleware.cors import CORSMiddleware

# The Pydantic models that describe the shape of an invoice (see models.py)
from models import Invoice, InvoiceUpdate

# Import the whole module, then call its functions as service.xxx().
# This makes it obvious in the code which layer each function comes from.
import service

# Create the application object. uvicorn looks for this variable name ("app").
app = FastAPI()

# Allow the web page to read responses from this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # for learning only
    allow_methods=["*"],       #allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# ---------- READ ----------

# @app.get(...) is a DECORATOR: it registers the function below as the handler
# for GET requests to /invoices. When a request arrives, FastAPI calls read_invoices().
#
# response_model tells FastAPI what the response looks like:
#   - it validates the output and converts it to JSON
#   - it shows the shape in the /docs page
# list[Invoice] means "a list of Invoice objects".
@app.get("/invoices", response_model=list[Invoice])
def read_invoices():
    # No status_code given, so FastAPI uses the default: 200 OK.
    return service.get_all_invoices()


# {invoice_id} in the path is a "path parameter".
# For GET /invoices/INV-101, FastAPI passes "INV-101" into the function
# argument with the SAME name (invoice_id). ": str" tells FastAPI its type.
@app.get("/invoices/{invoice_id}", response_model=Invoice)
def read_invoice(invoice_id: str):
    invoice = service.get_invoice(invoice_id)
    if invoice is None:
        # raise HTTPException stops the function and sends this error to the client:
        #   status 404 with the body {"detail": "Invoice not found"}
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


# ---------- CREATE ----------

# Because the argument type is a Pydantic model (Invoice), FastAPI reads it
# from the JSON REQUEST BODY (not the URL) and validates it:
#   - missing required field, or "abc" for amount -> 422 Unprocessable Entity, automatically
#   - the function is only called when the data is valid
# status_code=201 means "Created", the standard success code for POST.
@app.post("/invoices", response_model=Invoice, status_code=201)
def create_invoice(invoice: Invoice):
    created = service.create_invoice(invoice)
    if created is None:
        # service returns None when the id already exists.
        # 409 Conflict: the request clashes with existing data (duplicate id).
        raise HTTPException(status_code=409, detail="Invoice ID already exists")
    return created


# ---------- UPDATE ----------

# PUT uses BOTH:
#   - a path parameter (invoice_id)   -> WHICH invoice to change
#   - a request body (InvoiceUpdate)  -> the NEW values
# FastAPI tells them apart by type: a plain str matching {invoice_id} comes from the URL,
# a Pydantic model comes from the body.
# PUT replaces the whole record, so the body must contain all the editable fields.
@app.put("/invoices/{invoice_id}", response_model=Invoice)
def update_invoice(invoice_id: str, changes: InvoiceUpdate):
    updated = service.update_invoice(invoice_id, changes)
    if updated is None:
        # service returns None when no invoice has this id.
        raise HTTPException(status_code=404, detail="Invoice not found")
    return updated


# ---------- DELETE ----------

# No response_model here: the function returns a plain dictionary,
# which FastAPI converts to JSON as it is.
@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: str):
    # service.delete_invoice returns True if it deleted something, False if the id wasn't found.
    if not service.delete_invoice(invoice_id):
        raise HTTPException(status_code=404, detail="Invoice not found")
    # f-string: {invoice_id} is replaced by the actual id, e.g. "Invoice INV-106 deleted"
    return {"message": f"Invoice {invoice_id} deleted"}
