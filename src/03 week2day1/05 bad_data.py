# Validate bad invoice data with Pydantic
#
# Each record below breaks the Invoice rules in a different way. The loop tries
# to build an Invoice from each one, catches the ValidationError Pydantic
# raises, and prints it, so we can see exactly which rule each record broke.

# BaseModel:       parent class that gives the model its validation behaviour.
# Field:           adds extra rules to a field (here, gt=0).
# ValidationError: the error Pydantic raises when data doesn't fit the model.
from pydantic import BaseModel, Field, ValidationError

# Optional[str] means "a str or None".
from typing import Optional


class Invoice(BaseModel):
    # Required: no default, so a record without invoice_id is rejected.
    invoice_id: str

    # Optional: can be a str or None, and defaults to None when left out.
    vendor_name: Optional[str] = None

    # Required, and gt=0 means "greater than 0": 0 and negative numbers are rejected.
    amount: float = Field(gt=0)

    # Defaults to "PENDING" when left out. Any string is accepted, even "".
    status: str = "PENDING"


# A list of invoices, each one wrong in a different way
bad_invoice_data = [
    {   # 1. negative amount
        # Fails: -100 is not greater than 0 (error type: greater_than).
        "invoice_id": "INV-101",
        "vendor_name": "ABC Ltd",
        "amount": -100,
        "status": "PENDING"
    },
    {   # 2. no invoice_id, no vendor_name, empty status
        # Only the missing invoice_id fails (error type: missing).
        # A missing vendor_name is allowed because it defaults to None, and an
        # empty status "" is still a valid str. Pydantic doesn't reject empty
        # strings unless you add a rule such as Field(min_length=1).
        "amount": 200,
        "status": ""
    },
    {   # 3. zero amount
        # Fails: 0 is not greater than 0 (gt is strict; ge=0 would allow 0).
        "invoice_id": "INV-103",
        "vendor_name": "LMN Corp",
        "amount": 0,
        "status": "PENDING"
    }
]

for data in bad_invoice_data:
    # try/except catches the error for this record and moves on to the next
    # one, instead of stopping the program at the first bad record.
    try:
        # **data unpacks the dict into keyword arguments, so this is the same as
        # Invoice(invoice_id="INV-101", vendor_name="ABC Ltd", amount=-100, ...).
        # Pydantic validates every field here and raises ValidationError if any fail.
        invoice = Invoice(**data)

        # Only reached when the record is valid.
        print(invoice)
    except ValidationError as e:
        # The error message lists every failing field, the rule it broke
        # (e.g. greater_than, missing) and the input value that caused it.
        print(f"Validation error for data {data}: {e}")
ation error for data {data}: {e}")