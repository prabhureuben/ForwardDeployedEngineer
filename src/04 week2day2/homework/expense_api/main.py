# main.py  (Part E - the waiter)
# Takes requests, asks the storekeeper (repository) and the chef (service), and replies.
# No file reading, no JSON handling and no SQL in this file.
#
#   Customer --> main.py --> repository.py --> PostgreSQL
#                   |
#                   +------> service.py (approval rules, summary)
#
# Run it from this folder:   uvicorn main:app --reload
# Then open http://127.0.0.1:8000/docs (Swagger) to try every endpoint.

from fastapi import FastAPI, HTTPException

import repository
import service
from models import Expense, ExpenseWithApproval

app = FastAPI(title="Expense Claims API")


@app.get("/expenses", response_model=list[ExpenseWithApproval])
def list_expenses():
    # Fetch every row, then let the chef add an "approval" to each one.
    return [service.with_approval(e) for e in repository.get_all_expenses()]


# {expense_id} is a path parameter. ": int" makes FastAPI convert it, and reply 422
# automatically for something like /expenses/abc.
@app.get("/expenses/{expense_id}", response_model=ExpenseWithApproval)
def get_expense(expense_id: int):
    expense = repository.get_expense(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return service.with_approval(expense)


# The body is checked against the Expense form before this function runs:
# a bad amount ("abc", -5) gets a 422 with a clear message and never reaches here.
@app.post("/expenses", response_model=ExpenseWithApproval, status_code=201)
def create_expense(expense: Expense):
    if repository.get_expense(expense.id) is not None:
        raise HTTPException(status_code=400, detail=f"Expense id {expense.id} already exists")
    # model_dump() turns the Pydantic object into a plain dict for the storekeeper.
    saved = repository.add_expense(expense.model_dump())
    return service.with_approval(saved)


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    if not repository.delete_expense(expense_id):
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"deleted": expense_id}


@app.get("/summary")
def get_summary():
    return service.summarize(repository.get_all_expenses())
