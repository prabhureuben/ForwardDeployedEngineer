# invoice_api/main.py - the "waiter"
# Takes the request, asks the storekeeper and the chef, and replies.
# It never opens a file and never decides an approval itself.
#
# Run (from the invoice_api folder):  uvicorn main:app --reload
# Test in Swagger:                    http://127.0.0.1:8000/docs

from typing import Optional

from fastapi import FastAPI, HTTPException

from models import Invoice                              # order form
from repository import load_invoices, save_invoices     # storekeeper
from service import (                                   # chef
    count_by_approval,
    determine_approval,
    filter_by_approval,
    find_invoice,
)

app = FastAPI(title="Invoice API")


def with_approval(invoice: dict) -> dict:
    """Return a copy of the invoice with an 'approval' field added by the chef.

    {**invoice, ...} builds a new dict, so 'approval' is only in the reply and
    is never written back to invoices.json.
    """
    return {**invoice, "approval": determine_approval(invoice)}


# GET /invoices -> every invoice, each with its approval.
# Bonus: GET /invoices?approval=MANAGER_REVIEW returns only those invoices.
# A function argument that is not in the path becomes a query parameter
# (the part after '?'). Optional with default None means it can be left out.
@app.get("/invoices")
def get_all_invoices(approval: Optional[str] = None) -> list[dict]:
    invoices = load_invoices()
    if approval is not None:
        invoices = filter_by_approval(invoices, approval)
    return [with_approval(invoice) for invoice in invoices]


# GET /invoices/{invoice_id} -> one invoice, or 404 if it doesn't exist.
# The {invoice_id} part of the path is passed in as the argument, and the
# ': int' hint makes FastAPI convert it (and reply 422 for something like /invoices/abc).
@app.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int) -> dict:
    invoice = find_invoice(load_invoices(), invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")
    return with_approval(invoice)


# POST /invoices -> save a new invoice sent in the request body.
# FastAPI validates the body against Invoice first; a bad body gets an
# automatic 422 and this function never runs.
@app.post("/invoices")
def create_invoice(invoice: Invoice) -> dict:
    invoices = load_invoices()

    # Bonus: refuse a duplicate id with 400 Bad Request.
    if find_invoice(invoices, invoice.id) is not None:
        raise HTTPException(status_code=400, detail=f"Invoice {invoice.id} already exists")

    # model_dump() turns the Pydantic model into a plain dict, the same
    # format as the other invoices in the file.
    new_invoice = invoice.model_dump()
    invoices.append(new_invoice)
    save_invoices(invoices)

    return with_approval(new_invoice)


# DELETE /invoices/{invoice_id} -> remove one invoice, or 404 if it doesn't exist.
@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: int) -> dict:
    invoices = load_invoices()
    invoice = find_invoice(invoices, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")

    # list.remove() deletes that exact dict from the list.
    invoices.remove(invoice)
    save_invoices(invoices)

    return {"message": f"Invoice {invoice_id} deleted", "invoice": invoice}


# Bonus: GET /summary -> how many invoices fall under each approval level.
@app.get("/summary")
def get_summary() -> dict[str, int]:
    return count_by_approval(load_invoices())
