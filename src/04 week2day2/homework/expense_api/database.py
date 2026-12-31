# database.py  (Part D)
# One job: give the rest of the project a connection to PostgreSQL.
# The connection URL (with the password) lives in .env, never in the code.

import os
from pathlib import Path

import psycopg                      # psycopg 3: the PostgreSQL driver
from dotenv import load_dotenv
from psycopg.rows import dict_row   # makes every row come back as a dict

# Load .env from THIS file's folder, so it is found whichever folder you start from.
# load_dotenv does NOT overwrite a DATABASE_URL that is already set in the environment.
load_dotenv(Path(__file__).parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection() -> psycopg.Connection:
    """Open a new connection. Rows come back as dicts, e.g. {"id": 1, "employee": ...}."""
    if not DATABASE_URL:
        # A clear message is better than psycopg's confusing "no password supplied".
        raise RuntimeError("DATABASE_URL is not set. Copy .env.example to .env and fill it in.")
    # Use it with "with":   with get_connection() as conn:
    # In psycopg 3, leaving the "with" block COMMITS (or rolls back on error)
    # AND closes the connection.
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)
