# models.py  (Part B - the order form)
# Pydantic models describe the SHAPE of an expense. FastAPI uses them to check request
# bodies: a wrong type or a non-positive amount is rejected with a 422 automatically.
#
# The form checks SHAPE only (is amount a positive number? is id an int?).
# Business decisions (is this claim INVALID? does it need review?) belong to the chef,
# service.py - that is why a missing employee is allowed here.

from pydantic import BaseModel, Field


class Expense(BaseModel):
    id: int                         # required: no default value
    employee: str | None = None     # optional: may be missing or null
    category: str                   # required
    # Field(gt=0) = "greater than 0". amount=-5 fails with "Input should be greater than 0".
    # A string like "4200" is converted to 4200.0; "abc" fails with "not a valid number".
    amount: float = Field(gt=0)
    status: str = "PENDING"         # optional, defaults to PENDING


class ExpenseWithApproval(Expense):
    # The shape the API sends BACK: an Expense plus the chef's decision.
    # Inheriting from Expense means we only add the new field.
    # Used as response_model in main.py, so Swagger (/docs) shows the "approval" field.
    approval: str
