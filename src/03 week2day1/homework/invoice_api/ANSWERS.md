# Answers

## 1. Why does `main.py` not call `open()` directly?

Reading and writing the JSON file is the storekeeper's job, so all file access lives in `repository.py`, and `main.py` only takes the request, asks the other files, and replies.
That keeps the file logic in one place: if the file path or format changes, only `repository.py` needs editing, and `main.py` stays short and easy to read.

## 2. If the JSON file became a PostgreSQL database, which file would change? Which files would not?

Only `repository.py` would change: `load_invoices()` and `save_invoices()` would talk to PostgreSQL instead of `data/invoices.json`, but still return and accept the same list of invoices.
`models.py`, `service.py` and `main.py` would not change, because they never know where the data is stored; they only call the repository functions.

## 3. Where did the missing-vendor rule go, in `models.py` or `service.py`? Why?

It went in `service.py`, because "no vendor means INVALID" is a business rule, and business rules belong to the chef.
`models.py` only checks the shape of the data, so `vendor` is `Optional` there: an invoice without a vendor is still accepted and stored, then marked `INVALID` instead of being rejected with a 422.
