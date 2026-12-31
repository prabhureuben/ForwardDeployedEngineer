# query_param.py
# Reads ONE invoice from the "invoices" table in PostgreSQL, chosen by its invoice_id,
# using a PARAMETERISED query (the safe way to put a value into SQL).
#
# Flow:  .env file  -->  Database_url  -->  psycopg2.connect()  -->  SQL query + parameter  -->  one row
#
# Run it with:  python .\query_param.py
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

# The invoice to look up. Change this value to fetch a different invoice.
# (The name "invoices" holds a single id; a name like invoice_id would describe it better.)
invoices = "INV-101"

# ---------- 2. Connect and run the query ----------
# The connection URL has the format:
#   postgresql://<username>:<password>@<host>:<port>/<database_name>
#
# "with ... as conn" for a psycopg2 connection:
#   - if the block finishes normally, the transaction is COMMITTED (saved)
#   - if an error happens, the transaction is ROLLED BACK (undone)
#   - note: it does NOT close the connection; that happens here when the script ends
with psycopg2.connect(os.getenv("Database_url")) as conn:

    # A cursor is the object that sends SQL to the database and holds the results.
    # "with" closes the cursor automatically at the end of the block.
    with conn.cursor() as cursor:

        # ---------- The parameterised query ----------
        # %s is a PLACEHOLDER. psycopg2 replaces it with the value from the tuple,
        # adding quotes and escaping it correctly. PostgreSQL receives:
        #   SELECT * FROM invoices WHERE invoice_id = 'INV-101';
        #
        # Why not build the SQL yourself, e.g. with an f-string?
        #   f"SELECT * FROM invoices WHERE invoice_id = '{invoices}';"   <- NEVER do this
        # If the value came from a user and they typed   x' OR '1'='1
        # the query would become   ... WHERE invoice_id = 'x' OR '1'='1'
        # and return EVERY invoice. This attack is called SQL INJECTION.
        # With %s, that input is treated as plain text, never as SQL.
        #
        # Notes on the syntax:
        #   - %s is used for EVERY type (text, numbers, dates), not only strings,
        #     and it must NOT be wrapped in quotes: write  = %s  not  = '%s'
        #   - the values must be passed as a tuple (or list), even when there is only one.
        #     (invoices,) is a one-item tuple: the trailing comma is what makes it a tuple.
        #     (invoices) without the comma is just the string itself, and fails.
        #   - several placeholders take values in order:
        #       "... WHERE status = %s AND amount > %s", ("PENDING", 50000)
        cursor.execute("SELECT * FROM invoices WHERE invoice_id = %s;", (invoices,))

        # fetchone() returns ONLY the first result row, as a single tuple, e.g.
        #   ('INV-101', 'ABC Ltd', Decimal('85000.00'), 'PENDING')
        # or None if no invoice has that id.
        # (fetchall() would return a LIST of tuples instead. invoice_id is the primary key,
        #  so this query can match at most one row, which is why fetchone() fits here.)
        # The values are in the same order as the table's columns.
        # NUMERIC columns come back as Python Decimal (exact), not float.
        # A NULL in the database (e.g. INV-103's amount) comes back as None.
        rows = cursor.fetchone()

        # Prints the one matching row, or None if the invoice was not found.
        # (The variable holds a single row, so "row" would be a more accurate name than "rows".)
        print(rows)  #prints the matching invoice row