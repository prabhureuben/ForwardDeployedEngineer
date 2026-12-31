# Pydantic models for invoice data
#
# Pydantic checks data against the types you declare. When you create a model
# (for example Invoice(**some_dict)), it validates every field, converts values
# where it safely can (e.g. the string "85000" -> the float 85000.0), and raises
# a ValidationError that lists every field that is wrong.

# BaseModel: the parent class every Pydantic model inherits from; it adds the
#            validation and conversion behaviour.
# Field:     lets you add extra rules and info to a field (default value,
#            limits such as gt=0, a description).
from pydantic import BaseModel, Field

# Optional[str] means "a str or None". It describes the type only; a field is
# optional (not required) only when it also has a default value.
from typing import Optional


# The nested address object inside each invoice.
# It is defined before Invoice because Python runs a file from top to bottom:
# Invoice uses the name Address, so Address must already exist at that point,
# otherwise Python raises NameError: name 'Address' is not defined.
class Address(BaseModel):
    street: str                                    # required
    city: str                                      # required

    # Can be a str or None, and default=None means it may be left out.
    state: Optional[str] = Field(default=None, description="State of the address")  # optional

    # Kept as str, not int, so ZIP codes with leading zeros (e.g. "01234") aren't changed.
    zip: str                                       # required


# One invoice record, matching an item in invoices_address.json.
class Invoice(BaseModel):
    # No default value, so this field is required: leaving it out raises a
    # ValidationError ("Field required").
    invoice_id: str                                # required

    # Can be a str or None; default=None makes it optional, so it may be left out.
    # description is documentation only (shown in JSON schema / FastAPI docs).
    vendor_name: Optional[str] = Field(default=None, description="Name of the vendor")

    # Required (no default). Pydantic converts numeric strings like "85000" to a
    # float. gt=0 means "greater than 0", so 0, negative numbers and an empty
    # string "" (which can't be converted) all raise a ValidationError.
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")

    # A plain default value: if status is missing, it becomes "PENDING".
    status: str = "PENDING"                        # default value

    # Nested model: the 'address' value must be a dict (or Address object) that
    # passes all the checks in the Address model above.
    address: Address                               # nested model


invoice = Invoice(
    invoice_id="INV-101",
    vendor_name="ABC Ltd",
    amount="--10",  # Pydantic converts this string to a float
    status="PENDING",
    address={
        "street": "123 Main St",
        "city": "Metropolis",
        "state": "NY",
        "zip": "12345"
    }
)

print(invoice)