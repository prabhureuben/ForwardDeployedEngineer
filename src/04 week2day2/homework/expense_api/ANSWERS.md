# Week 2 Homework: Answers (Part G)

## 1. Row 7 has no employee. Pydantic accepts it and the chef marks it INVALID. Why is that split between the form and the chef?

The form (Pydantic model) only checks the shape of the data: is `amount` a positive number, is `id` an integer. A claim with no employee is still a well-formed record, so we keep it, store it and can report on it, instead of silently dropping it. Whether such a claim is acceptable is a business decision, and business rules live in one place, the chef (`service.py`). If the rule changes, only `service.py` changes, and the claim still appears in `/summary` as INVALID so someone can follow it up.

## 2. If the company moved from PostgreSQL to another database next month, which files would change and which would stay the same?

Only the storage layer changes: `database.py` (the connection), `repository.py` (the queries), `seed_db.py`, `data/schema.sql`, `requirements.txt` (the new driver) and the `DATABASE_URL` in `.env`. `main.py`, `service.py`, `models.py` and `load_csv.py` stay the same, because they never talk to the database directly. They only call the repository's four functions, and those keep the same names, inputs and return values.

## 3. Why do we write `WHERE id = %s` with a tuple, instead of putting the id inside the SQL string with an f-string?

With `%s`, psycopg sends the value separately from the SQL, so the database always treats it as data and never as SQL code. With an f-string, a value such as `1 OR 1=1` would become part of the query and could read or delete every row (SQL injection). The placeholder also handles quoting and types for us: names with apostrophes, `None` as `NULL`, numbers and dates.
