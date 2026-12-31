# day3/service_api_get/service.py
# Only business logic for approvals
#
# This is the "service layer": plain Python functions that hold the business
# rules. It has no FastAPI code, no file reading and no HTTP handling, so the
# same rules can be reused by an API endpoint, a script or a test, and the
# rules can change without touching the API code.


# determine the approval based on the invoice amount
# The type hints (amount: float, -> str) say the function takes a number and
# returns a string. Python doesn't enforce them; they document intent and help
# the editor spot mistakes.
def determine_approval(amount: float) -> str:
    # The checks run from top to bottom and stop at the first 'return', so the
    # order matters: the biggest limit must be checked first.
    # Over 100,000 -> needs a manager.
    if amount > 100000:
        return "MANAGER_REVIEW"
    # Over 50,000 (and up to 100,000, since the check above didn't return) -> a lead.
    if amount > 50000:
        return "LEAD_REVIEW"
    # 50,000 or less -> finance team.
    # Note: exactly 100000 gives LEAD_REVIEW and exactly 50000 gives
    # FINANCE_REVIEW, because '>' doesn't include the limit itself.
    return "FINANCE_REVIEW"


# approval function that uses the determine_approval function
# 'invoice' is expected to be an object with .vendor_name and .amount
# attributes, such as a Pydantic Invoice model (dot access, not invoice['amount']).
def approve_invoice(invoice):
    # 'not invoice.vendor_name' is True when the name is None or an empty string "",
    # so both count as missing.
    if not invoice.vendor_name:
        # raise stops the function and reports the problem to the caller.
        # The API layer can catch this ValueError and turn it into an HTTP error
        # (for example a 400 Bad Request).
        raise ValueError("Vendor name is required for approval.")
    # Vendor is present, so pass the amount to the rule above and return its result.
    return determine_approval(invoice.amount)
