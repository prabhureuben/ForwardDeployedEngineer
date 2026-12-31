# invoice_api/models.py - the "order form"
# Defines the shape of an invoice. Pydantic checks every incoming invoice
# against these rules before any of our code sees it.

from typing import Optional              # Optional[str] means "a str or None"
from pydantic import BaseModel, Field    # BaseModel adds validation; Field adds rules


class Invoice(BaseModel):
    # Required: no default, so a body without an id is rejected (422).
    id: int

    # Optional: can be a str or None, and defaults to None when left out.
    # A missing vendor is still a valid invoice here; the chef (service.py)
    # marks it INVALID. The form checks shape, the chef applies business rules.
    vendor: Optional[str] = None

    # Required. gt=0 means "greater than 0", so 0 and negative amounts get a 422.
    amount: float = Field(gt=0)

    # Defaults to "PENDING" when left out.
    status: str = "PENDING"
