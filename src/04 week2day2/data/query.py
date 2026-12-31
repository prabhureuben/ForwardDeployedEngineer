# query.py
# Reads every row from the "invoices" table in PostgreSQL and prints it.
#
# Flow:  .env file  -->  Database_url  -->  psycopg2.connect()  -->  SQL query  -->  rows
#
# Run it with:  python .\query.py
#
# Packages needed (install once into the .venv):
#pip install psycopg2
#pip install python-dotenv

import os                       # gives access to environment variables (os.getenv)
from dotenv import load_dotenv  # reads a .env file and turns each line into an environment variable

# ---------- 1. Load the settings from .env ----------
# load_dotenv() searches for a file named ".env" in THIS script's folder,
# then in each parent folder above it. It never searches sub-folders.
# That's why query.py must sit in the same folder as .env (data/), or below it.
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

        # execute() sends the SQL statement to PostgreSQL.
        cursor.execute("SELECT * FROM invoices;")

        # fetchall() returns every result row as a list of tuples, e.g.
        #   [('INV-101', 'ABC Ltd', Decimal('85000.00'), 'PENDING'), ...]
        # The values are in the same order as the table's columns.
        # NUMERIC columns come back as Python Decimal (exact), not float.
        # A NULL in the database (INV-103's amount) comes back as None.
        rows = cursor.fetchall()

        # Loop through the list and print one tuple (one table row) per line.
        for row in rows:
            print(row)  #prints each row in the invoices table
