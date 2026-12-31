# repository.py  (PostgreSQL version)
# The REPOSITORY layer is the only code that talks to the storage - now a PostgreSQL table
# instead of the JSON file.
#
#   main.py  -->  service.py  -->  repository.py  -->  database.py  -->  PostgreSQL
#   (HTTP)        (rules)          (SQL queries)       (connection)      (invoices table)
#
# It offers EXACTLY the same functions as the JSON repository, with the same inputs and
# return values:
#   read_all_invoices()                     -> list of dicts
#   read_invoice(invoice_id)                -> dict, or None if not found
#   write_invoice(invoice)                  -> nothing
#   update_invoice(invoice_id, invoice)     -> True if updated, False if not found
#   delete_invoice(invoice_id)              -> True if deleted, False if not found
# Because of that, service.py and main.py work unchanged: this is the payoff of the
# layered design. Only the storage changed, so only this file changed.
#
# The table these queries expect:
#   CREATE TABLE invoices (
#       invoice_id   VARCHAR(20)    PRIMARY KEY,
#       vendor_name  VARCHAR(100)   NOT NULL,
#       amount       NUMERIC(12, 2),
#       status       VARCHAR(20)    NOT NULL
#   );

from contextlib import contextmanager       # lets us write our own "with ..." blocks
from psycopg2.extras import RealDictCursor  # a cursor that returns rows as dictionaries

# Our own module (pg_db/database.py). This import works because uvicorn is started
# from the pg_db folder, so Python looks for modules there first.
from database import connect_to_database


# ---------- helper: one connection per operation ----------

# Each operation opens its own connection and closes it at the end, instead of sharing
# one connection created when the module is imported. Why?
#   - a shared connection opened at import time is never closed, and if the database
#     restarts, every later request fails with "connection already closed"
#   - after an error, a shared connection stays in a "failed transaction" state and
#     rejects every query until someone calls rollback()
#   - a web server handles several requests at once; sharing one connection between
#     them is not safe
# Opening a connection per request is a little slower; real applications use a
# CONNECTION POOL (a set of ready-made connections that are reused). This keeps it simple.
#
# @contextmanager turns this generator function into something usable with "with":
#     with get_cursor() as cursor:
#         cursor.execute(...)
# Code before "yield" runs when the "with" block starts; code after it runs when the
# block ends - even if an error happened inside it (thanks to "finally").
#
# Step by step, for   with get_cursor() as cursor:   in read_invoice() below:
#   1. get_cursor() runs up to "yield": connects, starts a transaction, creates a cursor
#   2. "yield cursor" hands the cursor over: it becomes the "cursor" variable in read_invoice()
#   3. read_invoice() runs its SQL inside its own "with" block
#   4. when that block ends, get_cursor() resumes after "yield":
#        "with conn" commits (or rolls back on error), then "finally" closes the connection
# This happens even when the block ends with "return": Python always finishes the
# "with" clean-up before the function actually returns its value.
#
# Why a helper at all? Without it, every function below would repeat the same
# connect / check / commit / close code. Now each one only contains its own SQL.
@contextmanager
def get_cursor():
    conn = connect_to_database()
    if conn is None:
        # connect_to_database() prints the reason and returns None on failure.
        # Raise a clear error instead of failing later with "'NoneType' has no attribute 'cursor'".
        # FastAPI turns an unhandled error into a 500 Internal Server Error.
        raise RuntimeError("Could not connect to the database")
    try:
        # "with conn" -> COMMIT if the block succeeds, ROLLBACK if it raises an error.
        #   INSERT / UPDATE / DELETE are only saved permanently after a commit.
        # RealDictCursor -> each row comes back as a dictionary, e.g.
        #   {"invoice_id": "INV-101", "vendor_name": "ABC Ltd", "amount": Decimal("85000.00"), ...}
        #   instead of a tuple ('INV-101', 'ABC Ltd', ...). service.py builds Invoice objects
        #   with Invoice(**row), which needs a dictionary, so this is the shape it expects.
        #   cursor_factory=... tells conn.cursor() WHICH kind of cursor to create.
        #
        # Data types coming back from PostgreSQL:
        #   NUMERIC amount -> Python Decimal('85000.00'); the Invoice model converts it to 85000.0
        #   NULL amount    -> Python None (and None going IN is stored as NULL)
        with conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                # "yield" hands the cursor to the code inside the caller's "with" block
                # and pauses here until that block finishes.
                yield cursor
    finally:
        # "with conn" does NOT close the connection, so close it ourselves.
        # "finally" runs whether the block succeeded or raised an error.
        conn.close()


# Note on error handling: these functions do NOT catch exceptions.
# If the query fails (database down, wrong table name...), the error travels up to FastAPI,
# which returns a 500 error and prints the full traceback in the terminal.
# Catching it here and returning None would make main.py answer "404 Invoice not found"
# even though the real problem is a broken database - a misleading answer.


# ---------- READ ----------

def read_all_invoices():
    with get_cursor() as cursor:
        # The columns are listed by name instead of "SELECT *". That way:
        #   - the result always has exactly the four keys the Invoice model expects,
        #     even if someone later adds a column (say, created_at) to the table
        #   - no data is fetched that nobody uses
        #   - the query itself documents which columns this code relies on
        #
        # ORDER BY gives a predictable order; without it, PostgreSQL may return rows in any order.
        cursor.execute(
            "SELECT invoice_id, vendor_name, amount, status FROM invoices ORDER BY invoice_id;"
        )
        # fetchall() -> a list of dictionaries (an empty list if the table is empty).
        return cursor.fetchall()


def read_invoice(invoice_id):
    with get_cursor() as cursor:
        # WHERE lets the DATABASE find the one row, instead of loading every row into Python
        # and looping (as the JSON version had to). invoice_id is the primary key, so
        # PostgreSQL finds it quickly using the key's index.
        #
        # %s is a placeholder: psycopg2 inserts the value safely (no SQL injection).
        # (invoice_id,) is a one-item tuple - the trailing comma makes it a tuple.
        cursor.execute(
            "SELECT invoice_id, vendor_name, amount, status FROM invoices WHERE invoice_id = %s;",
            (invoice_id,),
        )
        # fetchone() -> the matching row as a dictionary, or None if no row matched.
        # None is exactly what service.py checks for to send a 404.
        return cursor.fetchone()


# ---------- CREATE ----------

def write_invoice(invoice):
    # invoice is a dictionary from service.py:
    #   {"invoice_id": "INV-107", "vendor_name": "...", "amount": 95000.0, "status": "PENDING"}
    #
    # %(name)s is a NAMED placeholder: psycopg2 takes the value for each one from the
    # dictionary key with the same name. Easier to read than counting positional %s.
    # The duplicate-id rule is checked in service.py before this is called. If it were
    # skipped, the PRIMARY KEY would still block a duplicate with a "duplicate key" error.
    #
    # The SQL is split over two lines as two strings side by side; Python joins them into
    # one string. The space before each closing quote keeps the words from running together.
    with get_cursor() as cursor:
        cursor.execute(
            "INSERT INTO invoices (invoice_id, vendor_name, amount, status) "
            "VALUES (%(invoice_id)s, %(vendor_name)s, %(amount)s, %(status)s);",
            # The whole dictionary is passed (not a tuple), because the placeholders are named.
            invoice,
        )
    # Leaving the "with" block commits the INSERT, so the row is now saved.


# ---------- UPDATE ----------

def update_invoice(invoice_id, updated_invoice):
    # updated_invoice is a dictionary with all four fields (built in service.py).
    # SET lists the columns to change; WHERE picks WHICH row. Without WHERE,
    # EVERY row in the table would be updated!
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE invoices "
            "SET vendor_name = %(vendor_name)s, amount = %(amount)s, status = %(status)s "
            "WHERE invoice_id = %(invoice_id)s;",
            # {**updated_invoice, "invoice_id": invoice_id} builds a NEW dictionary:
            #   **updated_invoice       -> copy every key/value from updated_invoice
            #   "invoice_id": invoice_id -> then set invoice_id; a later key overwrites an earlier one
            # So the id used in WHERE is always the one from the URL, and the
            # original dictionary is left unchanged.
            {**updated_invoice, "invoice_id": invoice_id},
        )
        # rowcount = how many rows the statement changed: 1 if found, 0 if the id doesn't exist.
        # An UPDATE that matches no row is NOT an error in SQL - it just changes 0 rows -
        # so rowcount is the only way to know whether the invoice existed.
        # "cursor.rowcount > 0" is already True or False, so it can be returned directly.
        return cursor.rowcount > 0


# ---------- DELETE ----------

def delete_invoice(invoice_id):
    # As with UPDATE, the WHERE clause is essential: "DELETE FROM invoices;" alone
    # would delete EVERY row.
    with get_cursor() as cursor:
        cursor.execute("DELETE FROM invoices WHERE invoice_id = %s;", (invoice_id,))
        # 1 row deleted -> True; 0 rows (id not found) -> False, which main.py turns into a 404.
        return cursor.rowcount > 0
