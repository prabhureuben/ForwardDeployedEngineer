# invoice_api/service.py - the "chef"
# Only business rules. No open(), no json, no FastAPI in this file.
# Invoices arrive here as plain dicts (that's what repository.py returns).

from typing import Optional

# Every approval value determine_approval() can return, in rule order.
APPROVAL_LEVELS = ["INVALID", "FINANCE_REVIEW", "MANAGER_REVIEW", "STANDARD"]


def determine_approval(invoice: dict) -> str:
    """Return the approval level for one invoice.

    The checks run in order and stop at the first 'return', so the order matters.
    """
    # 1. No vendor -> INVALID.
    #    'not ...' is True for None and for an empty string "".
    #    .get() returns None instead of raising KeyError if the key is missing.
    if not invoice.get("vendor"):
        return "INVALID"

    amount = invoice["amount"]

    # 2. Strictly greater than 100000 -> FINANCE_REVIEW.
    #    '>' excludes the limit, so exactly 100000 falls through to the next rule.
    if amount > 100000:
        return "FINANCE_REVIEW"

    # 3. 25000 or more (up to and including 100000) -> MANAGER_REVIEW.
    #    '>=' includes the limit, so exactly 25000 is MANAGER_REVIEW.
    if amount >= 25000:
        return "MANAGER_REVIEW"

    # 4. Anything else (below 25000, e.g. 24999.99) -> STANDARD.
    return "STANDARD"


# Optional[dict] means "a dict or None".
def find_invoice(invoices: list[dict], invoice_id: int) -> Optional[dict]:
    """Return the invoice dict whose id matches invoice_id, or None if there isn't one."""
    for invoice in invoices:
        if invoice["id"] == invoice_id:
            return invoice  # stop at the first match
    return None  # the loop finished without a match


# Bonus: used by GET /invoices?approval=...
def filter_by_approval(invoices: list[dict], approval: str) -> list[dict]:
    """Return only the invoices whose approval matches (case-insensitive)."""
    # .upper() lets ?approval=manager_review work as well as MANAGER_REVIEW.
    wanted = approval.upper()
    return [invoice for invoice in invoices if determine_approval(invoice) == wanted]


# Bonus: used by GET /summary
def count_by_approval(invoices: list[dict]) -> dict[str, int]:
    """Return how many invoices fall under each approval level."""
    # Start every level at 0, so levels with no invoices still show up as 0.
    counts = {level: 0 for level in APPROVAL_LEVELS}
    for invoice in invoices:
        counts[determine_approval(invoice)] += 1
    return counts
