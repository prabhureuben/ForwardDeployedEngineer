# connect.py
# Tests the connection to PostgreSQL: if this script prints "Connected...",
# the username, password, host, port and database name in .env are all correct.
#
# Flow:  .env file  -->  Database_url  -->  psycopg2.connect()  -->  connection object
#
# Run it with:  python .\connect.py
#
# Packages needed (install once into the .venv):
#pip install psycopg2
#pip install python-dotenv

import os                       # gives access to environment variables (os.getenv)
from dotenv import load_dotenv  # reads a .env file and turns each line into an environment variable

# ---------- 1. Load the settings from .env ----------
# Why use a .env file? It keeps secrets such as the database password OUT of the code,
# so the code can be shared (e.g. on GitHub) without sharing the password.
# .env is listed in .gitignore, so git never commits it.
#
# load_dotenv() searches for ".env" in THIS script's folder, then in each parent folder.
# It never searches sub-folders, so this script must sit in the same folder as .env (or below it).
# After this call, the line "Database_url=postgresql://..." becomes an environment variable.
load_dotenv()


# os.getenv("Database_url") returns the value, or None if it was not found.
# Printing it is a quick check that .env was loaded.
# WARNING: this prints the PASSWORD too. Remove this line once the connection works.
print(os.getenv("Database_url"))  #prints the database url from .env file

#connect to the database using psycopg2
# psycopg2 is the PostgreSQL "driver": the library that lets Python talk to PostgreSQL.
import psycopg2

# ---------- 2. Open the connection ----------
# The connection URL has the format:
#   postgresql://<username>:<password>@<host>:<port>/<database_name>
#
# psycopg2.connect() logs in to the database server.
#   - success -> returns a connection object, stored in "conn"
#   - failure -> raises psycopg2.OperationalError and the script stops. Common messages:
#       "password authentication failed"  -> wrong password, OR the user doesn't exist
#                                            (the PostgreSQL log says which)
#       "no password supplied"            -> the URL was None: .env was not found
#       "database ... does not exist"     -> wrong database name, or it was never created
#       "Connection refused"              -> the PostgreSQL service is not running
conn = psycopg2.connect(os.getenv("Database_url"))

# This line only runs if connect() did NOT raise an error,
# so reaching it proves the connection works.
print("Connected to the database successfully!")

# Printing the connection object shows its details, e.g.
#   <connection object at 0x...; dsn: 'user=fde_user password=xxx dbname=fde_db host=localhost port=5432', closed: 0>
# psycopg2 hides the password as "xxx". "closed: 0" means the connection is open.
print(conn)  #prints the connection object

# Note: the connection is not closed explicitly here. Python closes it when the
# script ends. In a longer program, call conn.close() when you are done with it.
