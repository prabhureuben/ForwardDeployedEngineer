# Import the FastAPI class, which is used to build the web API
from fastapi import FastAPI

# Create the API application object.
# uvicorn finds it by this name: "uvicorn 05_get_invoices_api:app" -> file 05_get_invoices_api, variable app
app = FastAPI()

# Helper function: reads a CSV file and returns all its rows as a list of dictionaries
def read_from_csv(file_path):
    # Import Python's built-in csv module for reading CSV files
    import csv
    # Open the file in read mode ('r'); 'with' closes it automatically when the block ends
    with open(file_path, mode='r') as file:
        # DictReader uses the header line as keys and turns each row into a dictionary
        csv_reader = csv.DictReader(file)
        # List comprehension: collect every row from the reader into a list
        invoices = [row for row in csv_reader]
    # Return the list of invoice dictionaries to the caller
    return invoices

# Decorator: registers the function below to handle HTTP GET requests to the URL path /invoices
# e.g. opening http://127.0.0.1:8000/invoices in a browser calls get_invoices()
@app.get("/invoices")
def get_invoices():
    # Read the invoices and return them; FastAPI converts the list of dictionaries to JSON automatically.
    # The relative path is resolved from the folder uvicorn was started in, so start it from week1day2.
    return read_from_csv('data/invoices.csv')
