# models.py
# Pydantic models describe the SHAPE of an invoice: which fields it has and their types.
#
#   main.py  -->  service.py  -->  repository.py  -->  data/invoices.json
#      |              |
#      +---- both use models.py (the Invoice shape)
#
# FastAPI uses them to:
#   1. validate incoming request bodies (POST / PUT) - bad data is rejected with a 422 error
#   2. convert data types automatically (e.g. the string "85000" becomes the float 85000.0)
#   3. document the API in Swagger UI (http://127.0.0.1:8000/docs)
#
# service.py also uses them to validate the data read from the JSON file:
# Invoice(**invoice_dict) fails if a record has a missing or wrong-typed field.

# BaseModel       -> the parent class every Pydantic model inherits from
# field_validator -> a decorator for adding custom checks or clean-up to one field
from pydantic import BaseModel, field_validator


# "class Invoice(BaseModel)" means Invoice INHERITS from BaseModel:
# it gets all of Pydantic's validation and conversion features for free.
# We only list the fields, using the syntax   name: type
class Invoice(BaseModel):
    # A field with no default value is REQUIRED: leaving it out gives a validation error.
    invoice_id: str
    vendor_name: str
    # "float | None" means amount can be a number OR missing (None).
    # "= None" gives it a default, so a request body may leave it out.
    # (Fields with a default are OPTIONAL.)
    amount: float | None = None
    status: str

    # A validator runs custom logic on a field.
    # mode="before" means it runs BEFORE Pydantic tries to convert the value to float.
    # Our JSON file has "amount": "" for INV-103. float("") would fail,
    # so we turn an empty string into None first.
    #
    # Order of events for amount:
    #   raw value -> empty_string_to_none() -> Pydantic converts to float (or keeps None)
    #   ""        -> None                   -> None
    #   "85000"   -> "85000"                -> 85000.0
    #   "abc"     -> "abc"                  -> validation error (422 in the API)
    @field_validator("amount", mode="before")
    # @classmethod: the method receives the class (cls) instead of an object (self),
    # because it runs while the object is still being built. Pydantic requires it here.
    @classmethod
    def empty_string_to_none(cls, value):
        if value == "":
            return None
        # Any other value is passed on unchanged for Pydantic to convert.
        return value


class InvoiceUpdate(BaseModel):
    # Used by PUT. The invoice_id comes from the URL, not the body,
    # so it is not part of this model. The client sends only the fields that can change.
    # This also means a PUT request cannot change an invoice's id by accident.
    #
    # Example PUT body:  {"vendor_name": "ABC Ltd", "amount": 90000, "status": "PAID"}
    #
    # Note: this model does not have the empty-string validator, so "amount": ""
    # in a PUT body is rejected with a 422. Send null (or leave amount out) instead.
    vendor_name: str
    amount: float | None = None
    status: str
