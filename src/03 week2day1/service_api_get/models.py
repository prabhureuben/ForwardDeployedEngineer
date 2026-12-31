# day3/service_api_get/models.py
# Only data models (the shape and rules of the data)
#
# Keeping models in their own file means main.py, service.py and a future
# FastAPI app can all import the same Invoice, instead of each defining its own.

from typing import Optional              # Optional[str] means "a str or None"
from pydantic import BaseModel, Field    # BaseModel adds validation; Field adds rules


class Invoice(BaseModel):
    # Required: no default, so leaving it out raises a ValidationError.
    invoice_id: str

    # Optional: can be a str or None, and defaults to None when left out.
    # service.approve_invoice() rejects a missing vendor name later, at approval time.
    vendor_name: Optional[str] = Field(default=None, description="Name of the vendor")

    # Required. gt=0 means "greater than 0", so 0 and negative amounts are rejected.
    # Numeric strings like "85000" are converted to the float 85000.0.
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")

    # Defaults to "PENDING" when left out.
    status: str = "PENDING"
