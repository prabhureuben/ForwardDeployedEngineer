# day3/service_api_get/main.py
# Only the API layer: receives the HTTP request, calls the service, returns the response.
#
# Run with:  uvicorn main:app --reload
# Then open: http://127.0.0.1:8000/docs  to try the endpoint in the browser.

from service import approve_invoice          # business rules (service.py)
from fastapi import FastAPI, HTTPException   # web framework + HTTP error responses
from models import Invoice                   # data model (models.py)

# The FastAPI application. 'uvicorn main:app' means "the app object in main.py".
app = FastAPI()


# @app.post registers this function to handle POST requests to /approve-invoice/.
@app.post("/approve-invoice/")
async def approve_invoice_endpoint(invoice: Invoice):
    # Because the parameter is typed as Invoice, FastAPI reads the JSON request
    # body and validates it with the Pydantic model before this code runs.
    # Bad data (e.g. missing invoice_id, amount <= 0) gets an automatic
    # 422 Unprocessable Entity response, and this function is never called.
    try:
        # Pass the Invoice object itself, not invoice.dict():
        # approve_invoice() reads invoice.vendor_name with a dot, which works on
        # the model but raises AttributeError on a plain dict.
        approval_status = approve_invoice(invoice)
    except ValueError as e:
        # The service raises ValueError when vendor_name is missing.
        # HTTPException turns it into a 400 Bad Request with the message,
        # instead of a 500 Internal Server Error.
        raise HTTPException(status_code=400, detail=str(e))

    # FastAPI converts the returned dict to a JSON response (status 200).
    return {"invoice_id": invoice.invoice_id, "approval_status": approval_status}
