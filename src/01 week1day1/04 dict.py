invoice = {
    "customer": "John Doe",
    "amount": 1000,
    "status": "paid",
    "due_date": "2023-12-31",
    "notes": "Thank you for your business!"
}
print("Invoice Details:")   
print("Customer:", invoice["customer"]) 
print("Amount:", invoice["amount"]) 
print("Status:", invoice["status"]) 
print("Due Date:", invoice["due_date"]) 
print("Notes:", invoice["notes"])


invoice["status"] = "unpaid"
print("Updated Status:", invoice["status"])