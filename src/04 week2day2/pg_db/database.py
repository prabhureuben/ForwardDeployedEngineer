# database.py
# Provides ONE reusable function, connect_to_database(), that opens a connection to PostgreSQL.
#
# Unlike connect.py (a script you run once to test the connection), this file is a MODULE:
# other files import it and call the function whenever they need the database, e.g.
#
#     from database import connect_to_database
#     conn = connect_to_database()
#
# Keeping the connection code in one place means the URL, error handling and settings
# are written once. If the connection details ever change, only this file changes.
#
# Where it fits in the pg_db version of the invoice API:
#
#   main.py  -->  service.py  -->  repository.py  -->  database.py  -->  PostgreSQL
#   (HTTP)        (rules)          (SQL queries)       (connection)      (invoices table)
#
# Flow inside this file:  .env file  -->  Database_url  -->  psycopg2.connect()  -->  connection object
#
# Packages needed (install once into the .venv):
#pip install psycopg2
#pip install python-dotenv

import os                       # gives access to environment variables (os.getenv)
from dotenv import load_dotenv  # reads a .env file and turns each line into an environment variable
from pathlib import Path        # builds file paths that work on Windows, Mac and Linux

# ---------- 1. Load the settings from .env ----------
# Why use a .env file? It keeps secrets such as the database password OUT of the code,
# so the code can be shared (e.g. on GitHub) without sharing the password.
# .env is listed in .gitignore, so git never commits it.
#
# This code is at the TOP LEVEL of the module (not inside a function), so it runs
# once, the first time another file imports database.py.
#
# With no argument, load_dotenv() searches for ".env" in THIS file's folder, then in each
# parent folder. It never searches sub-folders or sibling folders.
# This file is in pg_db/, but .env is in data/ (a sibling folder):
#   04 week2day2/
#   |-- data/.env      <- the .env file is here
#   |-- pg_db/database.py
# A search from pg_db/ upward never reaches data/, so we give the path EXPLICITLY:
#   Path(__file__)          -> this file, pg_db/database.py
#   .parent                 -> the pg_db/ folder
#   .parent.parent          -> the 04 week2day2/ folder
#   / "data" / ".env"       -> 04 week2day2/data/.env
# This works whichever folder you start the program from.
# After loading, the line "Database_url=postgresql://..." becomes an environment variable.
load_dotenv(Path(__file__).parent.parent / "data" / ".env")


# os.getenv("Database_url") returns the value, or None if it was not found.
# Printing it is a quick check that .env was loaded.
# WARNING: this prints the PASSWORD too, every time the module is imported
# (e.g. every time uvicorn starts or reloads). Remove this line once the connection works.
print(os.getenv("Database_url"))  #prints the database url from .env file

#connect to the database using psycopg2
# psycopg2 is the PostgreSQL "driver": the library that lets Python talk to PostgreSQL.
import psycopg2


# ---------- 2. The reusable connection function ----------
# "def" creates a function: the code inside only runs when someone CALLS it,
# e.g. conn = connect_to_database(). Each call opens a NEW connection.
#
# Returns:
#   - a connection object if the login works
#   - None if anything goes wrong (the error is printed, not raised)
def connect_to_database():
    # try / except: run the code in "try"; if any line raises an error,
    # Python jumps straight to "except" instead of crashing the program.
    try:
        # ---------- Open the connection ----------
        # The connection URL has the format:
        #   postgresql://<username>:<password>@<host>:<port>/<database_name>
        #
        # psycopg2.connect() logs in to the database server.
        #   - success -> returns a connection object, stored in "conn"
        #   - failure -> raises psycopg2.OperationalError. Common messages:
        #       "password authentication failed"  -> wrong password, OR the user doesn't exist
        #                                            (the PostgreSQL log says which)
        #       "no password supplied"            -> the URL was None: .env was not found
        #       "database ... does not exist"     -> wrong database name, or it was never created
        #       "Connection refused"              -> the PostgreSQL service is not running
        conn = psycopg2.connect(os.getenv("Database_url"))

        # Only reached if connect() did NOT raise an error.
        print("Connected to the database successfully!")

        # Hand the open connection back to the caller.
        # The CALLER is now responsible for using it and closing it (conn.close()),
        # otherwise connections pile up on the server.
        return conn

    # "Exception" catches any error; "as e" stores it so its message can be printed.
    except Exception as e:
        print("Error connecting to the database:", e)
        # Returning None means the caller must check for it:
        #     conn = connect_to_database()
        #     if conn is None:
        #         ...handle the failure...
        # If the caller does not check, the real error shows up later and is confusing,
        # e.g. conn.cursor() fails with "'NoneType' object has no attribute 'cursor'".
        return None
