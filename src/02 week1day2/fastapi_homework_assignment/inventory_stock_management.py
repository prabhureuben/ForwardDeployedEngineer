# Activity 2: Inventory and Stock Management API
#
# Run from this folder (fastapi_homework_assignment):
#     uvicorn inventory_stock_management:app --reload
#     (module = this file's name without .py, app = the FastAPI object created below)
# Then try every endpoint at http://127.0.0.1:8000/docs
#
# ---------------------------------------------------------------------------
# LIMITATION OF CSV STORAGE (requirement 9)
# ---------------------------------------------------------------------------
# Every change is "read the whole file -> change the list -> write the whole file".
# If two requests do this at the same time, both read the same old data and the
# second write silently overwrites the first (a "lost update"). For example, two
# sales of 3 Keyboards from 15 could both save 12 instead of 9.
#
# What this file does about it: a threading.Lock makes changing requests take turns
# inside this one server process. That is not enough when the API runs as several
# processes or on several machines (e.g. uvicorn --workers 4), because each process
# has its own lock. It also reads and rewrites the whole file on every request,
# which gets slow as the file grows.
#
# In production: use a database such as PostgreSQL. It handles concurrent writes
# with transactions and row locks, and a sale can be one atomic statement:
#     UPDATE products SET quantity = quantity - 3
#     WHERE product_id = 201 AND quantity >= 3;
# If no row was updated, there was not enough stock. IDs come from the database
# (an auto-increment or sequence column), so they can never collide.
# ---------------------------------------------------------------------------

# Built-in module for reading and writing CSV files
import csv
# math.isfinite rejects "infinity" and "not a number" prices
import math
# os.replace swaps the temporary file in for the real one in a single step
import os
# Lock that makes changing requests take turns (see the limitation note above)
import threading
# Creates a uniquely named temporary file for safe writing
import tempfile
# asynccontextmanager turns the lifespan function into code that runs at startup
from contextlib import asynccontextmanager
# Decimal counts decimal places exactly (a float like 0.1 is not stored exactly)
from decimal import Decimal
# Path builds file paths that work on Windows, macOS and Linux
from pathlib import Path
# Optional[x] means "an x, or None"; used for values the client may leave out
from typing import Optional

# FastAPI       -> builds the web API
# HTTPException -> stops the request and sends an error response (404, 409, 422 ...)
# Response      -> a plain response with no body, used for 204 No Content
from fastapi import FastAPI, HTTPException, Response
# BaseModel is the parent class for request body models; Pydantic checks the JSON against it
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# Files live next to this script, so they are found whichever folder uvicorn starts from
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "inventory.csv"
# Durable ID counter: stores the last ID given out, so IDs are never reused,
# even after the product with the highest ID is deleted and the server restarts
COUNTER_PATH = BASE_DIR / "inventory_id_counter.txt"

# Exact column order of the CSV header; DictWriter writes columns in this order
FIELDNAMES = ["product_id", "product_name", "category", "unit_price", "quantity", "reorder_level"]

# IDs start after this number when there is no data yet (first ID = 201, like the sample)
FIRST_ID_BASE = 200

# One lock for the whole app: only one request at a time may read-modify-write the files
file_lock = threading.Lock()


# ---------------------------------------------------------------------------
# Startup: create the CSV if it is missing (requirement 1)
# ---------------------------------------------------------------------------

def ensure_csv_exists():
    """Create the CSV with only the header line if it does not exist yet."""
    if not CSV_PATH.exists():
        write_products([])  # An empty list writes just the header


# FastAPI runs the code before 'yield' once, when the server starts
# (and the code after 'yield' when it stops; nothing is needed there)
@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_csv_exists()
    yield


# Create the API application object; the title is shown at the top of the /docs page
app = FastAPI(title="Inventory and Stock Management", lifespan=lifespan)


# ---------------------------------------------------------------------------
# Request body models (Pydantic checks the data types for us)
# If the JSON is missing a required field or has the wrong type (e.g. quantity: "abc"),
# FastAPI rejects it with 422 before our function even runs.
# ---------------------------------------------------------------------------

# POST and PUT body: all five editable fields are required
# (no product_id: the server generates it and it can never be changed)
class ProductIn(BaseModel):
    product_name: str
    category: str
    unit_price: float
    quantity: int
    reorder_level: int


# PATCH body: every field is optional, because PATCH changes only what is sent
class ProductPatch(BaseModel):
    product_name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    quantity: Optional[int] = None
    reorder_level: Optional[int] = None


# Body for /sell and /restock, e.g. {"quantity": 3}
class QuantityIn(BaseModel):
    quantity: int


# ---------------------------------------------------------------------------
# CSV helpers
# ---------------------------------------------------------------------------

def read_products():
    """Read every row of the CSV and return a list of dictionaries with proper types."""
    ensure_csv_exists()  # In case the file was deleted while the server was running
    with open(CSV_PATH, mode="r", newline="", encoding="utf-8") as file:
        # DictReader turns each line into a dictionary keyed by the header (requirement 2)
        rows = list(csv.DictReader(file))
    # Every CSV value is text; convert to numbers so calculations and JSON are correct
    for row in rows:
        row["product_id"] = int(row["product_id"])
        row["unit_price"] = float(row["unit_price"])
        row["quantity"] = int(row["quantity"])
        row["reorder_level"] = int(row["reorder_level"])
    return rows


def write_products(rows):
    """
    Save all rows safely (requirements 3, 4, 5 and 6).

    The rows go into a temporary file first. Only when that write has fully
    succeeded does os.replace swap it in for inventory.csv. If the program crashes
    halfway, the original file is untouched, so it is never left half-written.
    """
    # Create the temporary file in the same folder, so os.replace is a simple rename
    fd, temp_path = tempfile.mkstemp(dir=BASE_DIR, prefix="inventory_", suffix=".tmp")
    try:
        with os.fdopen(fd, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()     # Exactly one header line, at the top
            writer.writerows(rows)   # Then every row, in the FIELDNAMES column order
        os.replace(temp_path, CSV_PATH)  # Swap in the new file in one step
    except Exception:
        # Something went wrong: delete the temporary file and keep the original
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


def next_product_id(rows):
    """Return a new ID that has never been used (requirement 8)."""
    # Last ID given out, from the counter file (0 if the file does not exist yet)
    last_issued = int(COUNTER_PATH.read_text()) if COUNTER_PATH.exists() else 0
    # Highest ID currently in the CSV (FIRST_ID_BASE if there are no rows)
    highest_in_csv = max((r["product_id"] for r in rows), default=FIRST_ID_BASE)
    # Taking the larger of the two covers both cases:
    #   - counter is ahead  -> a deleted product's ID is not reused
    #   - CSV is ahead      -> rows added by hand, or a missing counter file, cause no clash
    return max(last_issued, highest_in_csv) + 1


def save_counter(new_id):
    """Remember the last ID given out, so it survives a server restart."""
    COUNTER_PATH.write_text(str(new_id))


def find_index(rows, product_id):
    """Return the list position of the product, or raise 404 if it does not exist."""
    # enumerate gives both the position (index) and the item (row) on each pass
    for index, row in enumerate(rows):
        if row["product_id"] == product_id:
            return index
    raise HTTPException(status_code=404, detail=f"Product {product_id} not found")


def is_low_stock(product):
    """Rule 6: a product is low stock when quantity <= reorder_level."""
    return product["quantity"] <= product["reorder_level"]


# ---------------------------------------------------------------------------
# Validation: all product rules in one place, used by POST, PUT and PATCH
# It runs BEFORE anything is saved, so a failed check never changes the CSV (requirement 7)
# ---------------------------------------------------------------------------

def validate_product(record, rows):
    """
    Check a complete (final) product record against rules 1-5.
    Raises 422 for invalid values and 409 for a duplicate product_name.
    Returns the record with product_name and category trimmed of extra spaces.
    """
    # Rule 1: product_name and category cannot be empty (spaces only counts as empty)
    record["product_name"] = record["product_name"].strip()
    record["category"] = record["category"].strip()
    if not record["product_name"]:
        raise HTTPException(status_code=422, detail="product_name cannot be empty")
    if not record["category"]:
        raise HTTPException(status_code=422, detail="category cannot be empty")

    # Rule 3: unit_price must be a real number greater than 0 ...
    price = record["unit_price"]
    if not math.isfinite(price) or price <= 0:
        raise HTTPException(status_code=422, detail="unit_price must be greater than 0")
    # ... with at most two decimal places. Decimal(str(price)) keeps the digits exactly as
    # written, and its exponent says how many decimal places there are (-3 means 3 places).
    if Decimal(str(price)).as_tuple().exponent < -2:
        raise HTTPException(status_code=422, detail="unit_price can have at most two decimal places")

    # Rules 4 and 5: quantity and reorder_level must be 0 or more
    # (Pydantic has already made sure they are whole numbers)
    if record["quantity"] < 0:
        raise HTTPException(status_code=422, detail="quantity cannot be negative")
    if record["reorder_level"] < 0:
        raise HTTPException(status_code=422, detail="reorder_level cannot be negative")

    # Rule 2: product_name must be unique, ignoring upper/lower case.
    # The product's own row is skipped, so an update may keep its own name.
    for row in rows:
        if (row["product_id"] != record["product_id"]
                and row["product_name"].lower() == record["product_name"].lower()):
            raise HTTPException(
                status_code=409,  # 409 Conflict: clashes with an existing product
                detail=f"Product name '{record['product_name']}' is already used by product {row['product_id']}",
            )

    return record


def check_positive_quantity(quantity, action):
    """Rules 7 and 8: a sale or restock quantity must be a positive whole number."""
    if quantity <= 0:
        raise HTTPException(status_code=422, detail=f"{action} quantity must be greater than 0")


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

# 1. GET /products  (optional filters, combined with AND logic)
# e.g. /products?category=accessories&low_stock=true
# 'low_stock: Optional[bool]' makes FastAPI turn "true"/"false" in the URL into True/False
@app.get("/products")
def list_products(category: Optional[str] = None, low_stock: Optional[bool] = None):
    results = read_products()
    if category:
        # Exact category match, ignoring upper/lower case
        results = [p for p in results if p["category"].lower() == category.lower()]
    # 'is not None' matters here: low_stock=False is a real filter, not "no filter".
    # A plain 'if low_stock:' would skip the filter when the client sends false.
    if low_stock is not None:
        # Keep products whose low-stock state equals what was asked for:
        #   low_stock=true  -> only low-stock products
        #   low_stock=false -> only products that are NOT low stock
        results = [p for p in results if is_low_stock(p) == low_stock]
    return results


# 2. GET /products/{product_id}
@app.get("/products/{product_id}")
def get_product(product_id: int):
    rows = read_products()
    return rows[find_index(rows, product_id)]  # 404 if missing


# 3. POST /products  -> 201 Created
@app.post("/products", status_code=201)
def create_product(body: ProductIn):
    with file_lock:  # Only one changing request at a time
        rows = read_products()
        new_id = next_product_id(rows)
        # Build the full record: the new ID plus every field from the body
        record = {"product_id": new_id, **body.model_dump()}
        record = validate_product(record, rows)  # Raises (and saves nothing) if invalid

        rows.append(record)
        write_products(rows)   # Rewrite the whole file: one header, all rows (requirement 4)
        save_counter(new_id)   # Remember this ID so it is never given out again
        return record


# 4. PUT /products/{product_id}  -> replace every editable field
@app.put("/products/{product_id}")
def replace_product(product_id: int, body: ProductIn):
    with file_lock:
        rows = read_products()
        index = find_index(rows, product_id)  # 404 if missing
        # Build a brand-new record from the body; only the ID is kept from the old row
        record = {"product_id": product_id, **body.model_dump()}
        record = validate_product(record, rows)

        rows[index] = record
        write_products(rows)
        return record


# 5. PATCH /products/{product_id}  -> change only the fields sent
@app.patch("/products/{product_id}")
def update_product(product_id: int, body: ProductPatch):
    with file_lock:
        rows = read_products()
        index = find_index(rows, product_id)  # 404 if missing

        # exclude_unset=True keeps only the fields the client actually sent
        # e.g. {"unit_price": 2400, "reorder_level": 4} -> just those two
        changes = body.model_dump(exclude_unset=True)
        # A field sent as null, e.g. {"category": null}, would wipe the value, so refuse it
        for field, value in changes.items():
            if value is None:
                raise HTTPException(status_code=422, detail=f"{field} cannot be null")

        # Start from the existing row and overwrite only the sent fields.
        # In {**a, **b}, keys from b replace the same keys from a.
        record = {**rows[index], **changes}
        record = validate_product(record, rows)

        rows[index] = record
        write_products(rows)
        return record


# 6. DELETE /products/{product_id}  -> 204, or 409 if stock remains
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    with file_lock:
        rows = read_products()
        index = find_index(rows, product_id)  # 404 if missing

        # Rule 9: only a product with no stock left may be deleted
        if rows[index]["quantity"] != 0:
            raise HTTPException(
                status_code=409,
                detail=f"Cannot delete product {product_id}: {rows[index]['quantity']} still in stock",
            )

        rows.pop(index)
        write_products(rows)
        # 204 means "success, no body", so return an empty response
        return Response(status_code=204)


# 7. POST /products/{product_id}/sell  -> subtract stock
@app.post("/products/{product_id}/sell")
def sell_product(product_id: int, body: QuantityIn):
    with file_lock:
        rows = read_products()
        index = find_index(rows, product_id)  # 404 if missing
        product = rows[index]

        # Rule 7: the sale quantity must be positive ...
        check_positive_quantity(body.quantity, "Sale")
        # ... and there must be enough stock. Raising here means the CSV is not touched.
        if body.quantity > product["quantity"]:
            raise HTTPException(
                status_code=409,
                detail=f"Insufficient stock: requested {body.quantity}, available {product['quantity']}",
            )

        # Stock calculation: take the sold amount away from what is available
        product["quantity"] -= body.quantity
        write_products(rows)

        return {
            "product_id": product_id,
            "sold_quantity": body.quantity,
            "remaining_quantity": product["quantity"],
            # round(..., 2) avoids float noise such as 59.970000000000006
            "total_amount": round(body.quantity * product["unit_price"], 2),
        }


# 8. POST /products/{product_id}/restock  -> add stock
@app.post("/products/{product_id}/restock")
def restock_product(product_id: int, body: QuantityIn):
    with file_lock:
        rows = read_products()
        index = find_index(rows, product_id)  # 404 if missing
        product = rows[index]

        # Rule 8: the restock quantity must be positive
        check_positive_quantity(body.quantity, "Restock")

        # Rule 8: ADD to the existing quantity (+=), never replace it (=)
        product["quantity"] += body.quantity
        write_products(rows)

        return {
            "product_id": product_id,
            "added_quantity": body.quantity,
            "new_quantity": product["quantity"],
        }
