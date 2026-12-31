# service.py  (Part C - the chef)
# The business rules. No file access, no database, no FastAPI in this file:
# it only takes dictionaries in and returns values out. That makes it easy to test.
#
# Approval rules - checked IN ORDER, the first match wins:
#   1. No employee name                          -> INVALID
#   2. amount greater than 50000                 -> FINANCE_REVIEW
#   3. amount 10000 or more                      -> MANAGER_REVIEW
#   4. EQUIPMENT and amount 5000 or more         -> MANAGER_REVIEW
#   5. anything else                             -> AUTO_APPROVE
#
# Boundaries (note > versus >=):
#   50000 exactly         -> MANAGER_REVIEW   (rule 2 needs MORE than 50000)
#   10000 exactly         -> MANAGER_REVIEW   (rule 3 includes 10000)
#   EQUIPMENT 5000        -> MANAGER_REVIEW;  EQUIPMENT 4999.99 -> AUTO_APPROVE

# Constants: the names are written once here, so a typo cannot creep into the rules.
INVALID = "INVALID"
FINANCE_REVIEW = "FINANCE_REVIEW"
MANAGER_REVIEW = "MANAGER_REVIEW"
AUTO_APPROVE = "AUTO_APPROVE"


def determine_approval(expense: dict) -> str:
    """Return the approval decision for one expense dict."""
    employee = expense.get("employee")   # .get() returns None if the key is missing
    amount = expense["amount"]           # float from JSON / API, Decimal from PostgreSQL
    category = expense["category"]

    # Rule 1: missing employee. "not employee" is True for None AND for "".
    # .strip() also catches a name made only of spaces.
    if not employee or not employee.strip():
        return INVALID

    # Each rule RETURNS, so later rules only run if earlier ones did not match.
    # That is how "the first rule that matches wins" is implemented.
    if amount > 50000:
        return FINANCE_REVIEW
    if amount >= 10000:
        return MANAGER_REVIEW
    if category == "EQUIPMENT" and amount >= 5000:
        return MANAGER_REVIEW
    return AUTO_APPROVE


def with_approval(expense: dict) -> dict:
    """Return a COPY of the expense with an "approval" key added."""
    # {**expense, ...} copies every key into a new dict, so the original is not changed.
    return {**expense, "approval": determine_approval(expense)}


def summarize(expenses: list[dict]) -> dict:
    """Totals for a list of expenses: count, amount, per approval, per category."""
    # Start every approval at 0, so all four keys appear even when a count is zero.
    by_approval = {AUTO_APPROVE: 0, MANAGER_REVIEW: 0, FINANCE_REVIEW: 0, INVALID: 0}
    by_category: dict[str, float] = {}
    total_amount = 0.0

    for expense in expenses:
        # float() because PostgreSQL returns Decimal; adding Decimal to float would fail.
        amount = float(expense["amount"])
        total_amount += amount

        by_approval[determine_approval(expense)] += 1

        # .get(category, 0) -> the running total so far, or 0 the first time we see it.
        category = expense["category"]
        by_category[category] = by_category.get(category, 0) + amount

    return {
        "total_claims": len(expenses),
        # round(..., 2): adding floats can leave tiny errors like 96999.98999999999
        "total_amount": round(total_amount, 2),
        "by_approval": by_approval,
        "by_category": {name: round(total, 2) for name, total in by_category.items()},
    }
