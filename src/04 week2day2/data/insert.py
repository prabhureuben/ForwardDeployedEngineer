# insert.py
# Adds ONE new invoice to the "invoices" table in PostgreSQL,
# using a PARAMETERISED query (the safe way to put values into SQL),
# and prints the row exactly as it was saved.
#
# Flow:  .env file  -->  Database_url  -->  psycopg2.connect()  -->  INSERT ... RETURNING *  -->  saved row
#
# Run it with:  python .\insert.py
# Running it TWICE with the same invoice_id fails with a "duplicate key" error,
# because invoice_id is the table's PRIMARY KEY (no two rows can share it).
# Change the invoice_id below before each new run.
#
# Packages needed (install once into the .venv):
#pip install psycopg2
#pip install python-dotenv

import os                       # gives access to environment variables (os.getenv)
from dotenv import load_dotenv  # reads a .env file and turns each line into an environment variable

# ---------- 1. Load the settings from .env ----------
# load_dotenv() searches for a file named ".env" in THIS script's folder,
# then in each parent folder above it. It never searches sub-folders.
# That's why this script must sit in the same folder as .env (data/), or below it.
# After this call, the line "Database_url=postgresql://..." in .env
# becomes an environment variable named Database_url.
load_dotenv()


# os.getenv("Database_url") returns the value, or None if it was not found.
# Printing it is a quick check that .env was loaded.
# WARNING: this prints the PASSWORD too. Remove this line once the connection works.
print(os.getenv("Database_url"))  #prints the database url from .env file

#connect to the database using psycopg2
# psycopg2 is the PostgreSQL "driver": the library that lets Python talk to PostgreSQL.
import psycopg2

# The new invoice to insert, as a dictionary (the same shape as the records in invoices.json).
# Each key matches a column of the invoices table.
# (The name "invoices" holds a single invoice; a name like new_invoice would describe it better.)
invoices = {
        "invoice_id": "INV-107",
        "vendor_name": "FIN Technologies",
        "amount": 95000.0,
        "status": "PENDING"
    }

# ---------- 2. Connect and run the INSERT ----------
# The connection URL has the format:
#   postgresql://<username>:<password>@<host>:<port>/<database_name>
#
# "with ... as conn" for a psycopg2 connection:
#   - if the block finishes normally, the transaction is COMMITTED (saved)
#   - if an error happens, the transaction is ROLLED BACK (undone)
#   - note: it does NOT close the connection; that happens here when the script ends
#
# COMMIT matters for INSERT: psycopg2 starts a transaction automatically, and the new row
# is only made permanent when it is committed. Without the "with" block you would have to
# call conn.commit() yourself, or the insert would be thrown away when the script ends.
# It also means: if ANY line in the block fails (even after the INSERT ran), the insert is undone.
with psycopg2.connect(os.getenv("Database_url")) as conn:

    # A cursor is the object that sends SQL to the database and holds the results.
    # "with" closes the cursor automatically at the end of the block.
    with conn.cursor() as cursor:

        # ---------- The parameterised INSERT ----------
        # Syntax:  INSERT INTO <table> (<column1>, <column2>, ...) VALUES (<value1>, <value2>, ...)
        # Listing the column names makes the order explicit, so the query keeps working
        # even if someone later adds or reorders columns in the table.
        #
        # Each %s is a PLACEHOLDER. psycopg2 fills them IN ORDER from the tuple,
        # adding quotes and escaping each value correctly. PostgreSQL receives:
        #   INSERT INTO invoices (invoice_id, vendor_name, amount, status)
        #   VALUES ('INV-107', 'FIN Technologies', 95000.0, 'PENDING') RETURNING *;
        #
        # Why not build the SQL yourself, e.g. with an f-string?
        #   f"... VALUES ('{invoices['invoice_id']}', ...)"   <- NEVER do this
        # If a value came from a user (say, a vendor name typed into a form), it could contain
        # a quote and extra SQL that PostgreSQL would run. This attack is called SQL INJECTION.
        # With %s, every value is treated as plain data, never as SQL.
        # It also handles names with apostrophes, like O'Brien Ltd, which would break an f-string.
        #
        # Notes on the syntax:
        #   - %s is used for EVERY type (text, numbers, dates), not only strings,
        #     and it must NOT be wrapped in quotes: write  %s  not  '%s'
        #   - there must be exactly one value in the tuple for each %s
        #   - None in Python is stored as NULL in the database
        #
        # RETURNING * tells PostgreSQL to send back the row it has just inserted.
        # A plain INSERT returns NO rows, so calling fetchone() after it raises
        #   psycopg2.ProgrammingError: no results to fetch
        # With RETURNING, the INSERT produces a result just like a SELECT does.
        # It shows the values as actually STORED, e.g. 95000.0 becomes Decimal('95000.00')
        # because the amount column is NUMERIC(12, 2).
        # (RETURNING invoice_id would send back only that column.)
        cursor.execute(
            "INSERT INTO invoices (invoice_id, vendor_name, amount, status) "
            "VALUES (%s, %s, %s, %s) RETURNING *;",
            # One value per %s, in the same order as the column list above.
            (invoices["invoice_id"], invoices["vendor_name"], invoices["amount"], invoices["status"]),
        )
        # Note: the SQL is split over two lines with two strings side by side.
        # Python joins strings that are next to each other automatically,
        # so this is one SQL statement. The space before the closing quote keeps
        # "status)" and "VALUES" from being glued together.

        # fetchone() returns the row sent back by RETURNING, as a tuple, e.g.
        #   ('INV-107', 'FIN Technologies', Decimal('95000.00'), 'PENDING')
        # The values are in the same order as the table's columns.
        # NUMERIC columns come back as Python Decimal (exact), not float.
        rows = cursor.fetchone()

        # Prints the newly inserted row: proof that it was stored.
        # (The variable holds a single row, so "row" would be a more accurate name than "rows".)
        print(rows)  #prints the inserted invoice row
