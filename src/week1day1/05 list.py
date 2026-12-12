invoices = [
    {
        "customer": "John Doe",
        "amount": 1000, 
        "status": "paid",
        "due_date": "2023-12-31"
    },
    {
        "customer": "Jane Smith",
        "amount": 500, 
        "status": "unpaid",
        "due_date": "2023-11-30"
    }

]

for invoice in invoices:
    print("Invoice Details:")
    print("Customer:", invoice["customer"])
    print("Amount:", invoice["amount"])
    print("Status:", invoice["status"])
    print("Due Date:", invoice["due_date"])
    print()  # Print a blank line for better readability