# Activity 1: Course Enrollment Management API
#
# Run from this folder (fastapi_homework_assignment):
#     uvicorn course_enrollment_management:app --reload
#     (module = this file's name without .py, app = the FastAPI object created below)
# Then try every endpoint at http://127.0.0.1:8000/docs
#
# ---------------------------------------------------------------------------
# LIMITATION OF CSV STORAGE (CSV requirement 9)
# ---------------------------------------------------------------------------
# Every change is "read the whole file -> change the list -> write the whole file".
# If two requests do this at the same time, both read the same old data and the
# second write silently overwrites the first (a "lost update"). Two learners
# enrolling with the same email at the same moment could also both pass the
# duplicate check.
#
# What this file does about it: a threading.Lock makes changing requests take turns
# inside this one server process. That is not enough when the API runs as several
# processes or machines (e.g. uvicorn --workers 4), because each has its own lock.
#
# In production: use a database such as PostgreSQL. Transactions keep concurrent
# writes safe, a UNIQUE index on LOWER(email) blocks duplicates even under heavy
# load, and the database generates IDs (auto-increment / sequence) that never collide.
# ---------------------------------------------------------------------------

# Built-in module for reading and writing CSV files
import csv
# os.replace swaps the temporary file in for the real one in a single step
import os
# Built-in module for regular expressions (text patterns), used for the email check
import re
# Creates a uniquely named temporary file for safe writing
import tempfile
# Lock that makes changing requests take turns (see the limitation note above)
import threading
# asynccontextmanager turns the lifespan function into code that runs at startup
from contextlib import asynccontextmanager
# Path builds file paths that work on Windows, macOS and Linux
from pathlib import Path
# Optional[str] means "a str, or None"; used for values the client may leave out
from typing import Optional

# FastAPI     -> builds the web API
# HTTPException -> stops the request and sends an error response (404, 409, 422 ...)
# Response    -> a plain response with no body, used for 204 No Content
from fastapi import FastAPI, HTTPException, Response
# BaseModel is the parent class for request body models; Pydantic checks the JSON against it
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Settings and business data
# ---------------------------------------------------------------------------

# The CSV lives next to this script. Building the path from __file__ means the
# API finds the file no matter which folder uvicorn is started from.
#   __file__        -> the full path of this .py file
#   .parent         -> the folder that contains it
#   / "enrollments.csv" -> joins the folder and the file name into one path
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "enrollments.csv"
# Durable ID counter: stores the last ID given out, so IDs are never reused,
# even after the enrollment with the highest ID is deleted and the server restarts
COUNTER_PATH = BASE_DIR / "enrollments_id_counter.txt"

# IDs start after this number when there is no data yet (first ID = 101, like the sample)
FIRST_ID_BASE = 100

# One lock for the whole app: only one request at a time may read-modify-write the files
file_lock = threading.Lock()

# Exact column order of the CSV header; DictWriter writes columns in this order
FIELDNAMES = ["enrollment_id", "student_name", "email", "course", "fee_paid", "status"]

# Allowed courses and their total fees.
# A dictionary does two jobs: "course in COURSE_FEES" checks the course is allowed,
# and COURSE_FEES[course] gives its fee.
COURSE_FEES = {"Python": 12000, "Playwright": 15000, "FastAPI": 10000}

# Allowed status values
STATUSES = ["Active", "Completed", "Cancelled"]

# Simple email format check: something@something.something, with no spaces
#   ^ and $   -> the pattern must match the whole text, start to end
#   [^@\s]+   -> one or more characters that are not '@' and not whitespace
#   \.        -> a literal dot (a plain '.' would mean "any character")
# re.compile prepares the pattern once, so it is not rebuilt on every request
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------------------------------------------------------
# Startup: create the CSV if it is missing (CSV requirement 1)
# ---------------------------------------------------------------------------

def ensure_csv_exists():
    """Create the CSV with only the header line if it does not exist yet."""
    if not CSV_PATH.exists():
        write_enrollments([])  # An empty list writes just the header


# FastAPI runs the code before 'yield' once, when the server starts
# (and the code after 'yield' when it stops; nothing is needed there)
@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_csv_exists()
    yield


# Create the API application object; the title is shown at the top of the /docs page
app = FastAPI(title="Course Enrollment Management", lifespan=lifespan)


# ---------------------------------------------------------------------------
# Request body models (Pydantic checks the data types for us)
# If the JSON is missing a required field or has the wrong type (e.g. fee_paid: "abc"),
# FastAPI rejects it with 422 before our function even runs.
# ---------------------------------------------------------------------------

# POST body: no status here, because new enrollments always start as Active (rule 5)
# There is no enrollment_id either: the server generates it.
class EnrollmentCreate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int


# PUT body: every editable field is required, because PUT replaces the whole record
class EnrollmentReplace(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int
    status: str


# PATCH body: every field is optional, because PATCH changes only what is sent
# "= None" is the default value used when the client leaves the field out
class EnrollmentPatch(BaseModel):
    student_name: Optional[str] = None
    email: Optional[str] = None
    course: Optional[str] = None
    fee_paid: Optional[int] = None
    status: Optional[str] = None


# ---------------------------------------------------------------------------
# CSV helpers
# ---------------------------------------------------------------------------

def read_enrollments():
    """Read every row of the CSV and return a list of dictionaries."""
    # In case the file was deleted while the server was running
    ensure_csv_exists()
    # Open for reading; newline="" lets the csv module handle line endings;
    # 'with' closes the file automatically
    with open(CSV_PATH, mode="r", newline="", encoding="utf-8") as file:
        # DictReader turns each line into a dictionary keyed by the header;
        # list(...) collects all of them before the file is closed
        rows = list(csv.DictReader(file))
    # CSV values are always text; convert the number columns so the JSON looks right
    # (e.g. "fee_paid": 12000 instead of "fee_paid": "12000") and numbers compare as numbers
    for row in rows:
        row["enrollment_id"] = int(row["enrollment_id"])
        row["fee_paid"] = int(row["fee_paid"])
    return rows


def write_enrollments(rows):
    """
    Save all rows safely (CSV requirements 3-6).

    The rows go into a temporary file first. Only when that write has fully
    succeeded does os.replace swap it in for enrollments.csv. If the program crashes
    halfway, the original file is untouched, so it is never left half-written.
    This one function saves every change: create, update and delete.
    """
    # Create the temporary file in the same folder, so os.replace is a simple rename
    fd, temp_path = tempfile.mkstemp(dir=BASE_DIR, prefix="enrollments_", suffix=".tmp")
    try:
        with os.fdopen(fd, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()     # Exactly one header line, at the top
            writer.writerows(rows)   # Every row; numbers are turned back into text automatically
        os.replace(temp_path, CSV_PATH)  # Swap in the new file in one step
    except Exception:
        # Something went wrong: delete the temporary file and keep the original
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


def next_enrollment_id(rows):
    """Return a new ID that has never been used (CSV requirement 8)."""
    # Last ID given out, from the counter file (0 if the file does not exist yet)
    last_issued = int(COUNTER_PATH.read_text()) if COUNTER_PATH.exists() else 0
    # Highest ID currently in the CSV (FIRST_ID_BASE if there are no rows)
    highest_in_csv = max((r["enrollment_id"] for r in rows), default=FIRST_ID_BASE)
    # Taking the larger of the two covers both cases:
    #   - counter is ahead -> a deleted enrollment's ID is not reused
    #   - CSV is ahead     -> rows added by hand, or a missing counter file, cause no clash
    return max(last_issued, highest_in_csv) + 1


def save_counter(new_id):
    """Remember the last ID given out, so it survives a server restart."""
    COUNTER_PATH.write_text(str(new_id))


def find_index(rows, enrollment_id):
    """Return the list position of the enrollment, or raise 404 if it does not exist."""
    # enumerate gives both the position (index) and the item (row) on each pass
    for index, row in enumerate(rows):
        if row["enrollment_id"] == enrollment_id:
            return index  # Found: stop looking and return its position
    # The loop finished without finding it, so tell the client it does not exist.
    # Raising here means every endpoint that calls find_index gets the 404 for free.
    raise HTTPException(status_code=404, detail=f"Enrollment {enrollment_id} not found")


# ---------------------------------------------------------------------------
# Validation: all business rules in one place, used by POST, PUT and PATCH
# Keeping the rules in one function means the three endpoints can never disagree.
# ---------------------------------------------------------------------------

def validate_enrollment(record, rows, old_status=None):
    """
    Check a complete (final) enrollment record against all business rules.

    record     -> the record as it will be saved
    rows       -> all existing rows, for the duplicate email check
    old_status -> the status before this change (None when creating)

    Raises 422 for invalid values and 409 for a duplicate email.
    Returns the record with the name and email trimmed of extra spaces.
    """
    # Each check below raises an HTTPException on failure. 'raise' stops the function
    # immediately, so the first broken rule is the one reported to the client.

    # Rule 1: student_name cannot be empty (spaces only also counts as empty)
    # .strip() removes spaces at the start and end; an empty string counts as False
    record["student_name"] = record["student_name"].strip()
    if not record["student_name"]:
        raise HTTPException(status_code=422, detail="student_name cannot be empty")

    # Rule 2a: email must look like a valid email address
    # .match returns None (counts as False) when the text does not fit the pattern
    record["email"] = record["email"].strip()
    if not EMAIL_PATTERN.match(record["email"]):
        raise HTTPException(status_code=422, detail=f"Invalid email format: {record['email']}")

    # Rule 3: course must be one of the allowed courses
    # 'in' on a dictionary checks its keys: "Python", "Playwright", "FastAPI"
    if record["course"] not in COURSE_FEES:
        raise HTTPException(
            status_code=422,
            # ', '.join(COURSE_FEES) builds "Python, Playwright, FastAPI" from the keys
            detail=f"Invalid course '{record['course']}'. Allowed: {', '.join(COURSE_FEES)}",
        )

    # Rule 4: fee_paid must be 0 or more and must not exceed the course's total fee
    # Look up the fee of the chosen course (safe now, because rule 3 confirmed the course exists)
    course_fee = COURSE_FEES[record["course"]]
    if record["fee_paid"] < 0:
        raise HTTPException(status_code=422, detail="fee_paid cannot be negative")
    if record["fee_paid"] > course_fee:
        raise HTTPException(
            status_code=422,
            detail=f"fee_paid {record['fee_paid']} exceeds the {record['course']} course fee of {course_fee}",
        )

    # Status must be one of the allowed values
    if record["status"] not in STATUSES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid status '{record['status']}'. Allowed: {', '.join(STATUSES)}",
        )

    # Rule 7: a Cancelled enrollment cannot go back to Active or Completed
    # Compares the status before the change (old_status) with the new one.
    # Staying Cancelled is allowed, so other details of a cancelled record can still be edited.
    if old_status == "Cancelled" and record["status"] != "Cancelled":
        raise HTTPException(
            status_code=422,
            detail=f"A Cancelled enrollment cannot be changed to {record['status']}",
        )

    # Rule 6: Completed is allowed only when the full course fee has been paid
    if record["status"] == "Completed" and record["fee_paid"] != course_fee:
        raise HTTPException(
            status_code=422,
            # Two f-strings side by side inside brackets are joined into one string
            detail=f"Cannot mark Completed: fee_paid {record['fee_paid']} is less than the "
                   f"{record['course']} course fee of {course_fee}",
        )

    # Rule 2b: email must be unique (case-insensitive) among all other rows.
    # The record's own row is skipped, so an update may keep its own email.
    # .lower() on both sides makes "ARUN@example.com" equal to "arun@example.com".
    # This check is last so that 409 is only returned for otherwise valid data.
    for row in rows:
        if (row["enrollment_id"] != record["enrollment_id"]
                and row["email"].lower() == record["email"].lower()):
            raise HTTPException(
                status_code=409,  # 409 Conflict: the data clashes with an existing record
                detail=f"Email {record['email']} is already used by enrollment {row['enrollment_id']}",
            )

    # All rules passed: hand back the cleaned record (name and email trimmed)
    return record


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

# 1. GET /enrollments  (optional filters, combined with AND logic)
# Parameters that are not part of the path are read from the query string,
# e.g. /enrollments?course=FastAPI&status=Active  ->  course="FastAPI", status="Active"
# "= None" makes each filter optional.
@app.get("/enrollments")
def list_enrollments(course: Optional[str] = None,
                     status: Optional[str] = None,
                     search: Optional[str] = None):
    results = read_enrollments()
    # Each filter narrows the list further, so all given filters must match (AND)
    # A filter that was not sent is None, which counts as False, so its step is skipped.
    if course:
        # Exact match on course, ignoring upper/lower case
        results = [r for r in results if r["course"].lower() == course.lower()]
    if status:
        # Exact match on status, ignoring upper/lower case
        results = [r for r in results if r["status"].lower() == status.lower()]
    if search:
        # Partial match: 'in' checks whether the search text appears anywhere in the name
        results = [r for r in results if search.lower() in r["student_name"].lower()]
    # FastAPI converts the list of dictionaries to JSON; status 200 is the default
    return results


# 2. GET /enrollments/{enrollment_id}
# {enrollment_id} is a path parameter; 'enrollment_id: int' makes FastAPI convert it to a number
# (a non-number such as /enrollments/abc is rejected with 422 automatically)
@app.get("/enrollments/{enrollment_id}")
def get_enrollment(enrollment_id: int):
    rows = read_enrollments()
    # find_index returns the position, or raises 404 if the ID does not exist
    return rows[find_index(rows, enrollment_id)]


# 3. POST /enrollments  -> 201 Created
# status_code=201 replaces the default 200 for a successful request
# 'body: EnrollmentCreate' tells FastAPI to read the JSON body and check it against the model
@app.post("/enrollments", status_code=201)
def create_enrollment(body: EnrollmentCreate):
    # 'with file_lock:' makes changing requests take turns (see the limitation note at the top)
    with file_lock:
        rows = read_enrollments()
        # Server-generated ID that has never been used, even by a deleted enrollment
        new_id = next_enrollment_id(rows)

        # Build the full record:
        #   **body.model_dump() unpacks the body's fields (student_name, email, course, fee_paid)
        #   into this dictionary, between the ID and the status
        record = {
            "enrollment_id": new_id,
            **body.model_dump(),
            "status": "Active",  # Rule 5: new enrollments always start as Active
        }
        # Check every business rule; on failure this raises and nothing is saved
        record = validate_enrollment(record, rows)

        # Add the new record to the list and save the whole list to the CSV
        rows.append(record)
        write_enrollments(rows)
        save_counter(new_id)  # Remember this ID so it is never given out again
        # Return the complete new record, including its generated ID
        return record


# 4. PUT /enrollments/{enrollment_id}  -> replace every editable field
@app.put("/enrollments/{enrollment_id}")
def replace_enrollment(enrollment_id: int, body: EnrollmentReplace):
    with file_lock:
        rows = read_enrollments()
        index = find_index(rows, enrollment_id)   # 404 if the ID does not exist
        old_status = rows[index]["status"]        # Needed for rule 7 (Cancelled cannot go back)

        # Build a brand-new record from the body; only the ID is kept from the old row
        record = {"enrollment_id": enrollment_id, **body.model_dump()}
        record = validate_enrollment(record, rows, old_status)

        # Put the new record in the same position, replacing the old one, then save
        rows[index] = record
        write_enrollments(rows)
        return record


# 5. PATCH /enrollments/{enrollment_id}  -> change only the fields sent
@app.patch("/enrollments/{enrollment_id}")
def update_enrollment(enrollment_id: int, body: EnrollmentPatch):
    with file_lock:
        rows = read_enrollments()
        index = find_index(rows, enrollment_id)   # 404 if the ID does not exist
        old_status = rows[index]["status"]        # Needed for rule 7 (Cancelled cannot go back)

        # exclude_unset=True keeps only the fields the client actually sent
        # e.g. body {"fee_paid": 10000} -> changes = {"fee_paid": 10000}
        changes = body.model_dump(exclude_unset=True)
        # A field sent as null, e.g. {"email": null}, would wipe the value, so refuse it
        for field, value in changes.items():
            if value is None:
                raise HTTPException(status_code=422, detail=f"{field} cannot be null")

        # Start from the existing row and overwrite only the sent fields.
        # In {**a, **b}, keys from b replace the same keys from a.
        # The merged record is then validated as a whole, so a course change is checked
        # against the existing (or newly sent) fee_paid using the NEW course fee.
        record = {**rows[index], **changes}
        record = validate_enrollment(record, rows, old_status)

        # Replace the old row with the merged record and save
        rows[index] = record
        write_enrollments(rows)
        return record


# 6. DELETE /enrollments/{enrollment_id}  -> 204 No Content
@app.delete("/enrollments/{enrollment_id}", status_code=204)
def delete_enrollment(enrollment_id: int):
    with file_lock:
        rows = read_enrollments()
        index = find_index(rows, enrollment_id)   # 404 if the ID does not exist
        rows.pop(index)  # Rule 8: remove the row permanently
        write_enrollments(rows)  # Save the list without that row
        # 204 means "success, no body", so return an empty response
        return Response(status_code=204)
