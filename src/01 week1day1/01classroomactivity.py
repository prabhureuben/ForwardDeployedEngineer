# =====================================================================
# Activity 1 - Vendor spend report
# Practises: looping over a list of dictionaries, reading values by key,
#            adding and updating keys in a dictionary
# =====================================================================

# The invoice data.
# - The square brackets [ ] make a LIST: an ordered collection of items.
# - Each item in the list is a DICTIONARY, written with curly braces { }.
# - A dictionary stores "key": value pairs. Here every invoice has 3 keys:
#     "id"     -> the invoice number (a string)
#     "vendor" -> who sent the invoice (a string)
#     "amount" -> how much it is for (an integer)
# - Some vendors appear more than once: ABC Ltd has 3 invoices, XYZ Corp has 2.
invoices = [
    {"id": "INV-101", "vendor": "ABC Ltd", "amount": 85000},
    {"id": "INV-102", "vendor": "XYZ Corp", "amount": 142500},
    {"id": "INV-103", "vendor": "ABC Ltd", "amount": 550000},
    {"id": "INV-104", "vendor": "Delta Ltd", "amount": 25000},
    {"id": "INV-105", "vendor": "XYZ Corp", "amount": 47500},
    {"id": "INV-106", "vendor": "ABC Ltd", "amount": 120000},
]

# Step 1: create an EMPTY dictionary to hold the results.
# Key   = vendor name (e.g. "ABC Ltd")
# Value = that vendor's running total (e.g. 755000)
# It starts empty because we have not looked at any invoices yet.
total_by_vendor = {}

# Step 2: loop through the invoices one at a time.
# On each pass, the variable `invoice` holds ONE dictionary from the list:
#   pass 1 -> {"id": "INV-101", "vendor": "ABC Ltd", "amount": 85000}
#   pass 2 -> {"id": "INV-102", "vendor": "XYZ Corp", "amount": 142500}
#   ...and so on until all 6 invoices have been visited.
for invoice in invoices:
    # Read values out of the dictionary using their keys.
    # invoice["vendor"] means "give me the value stored under the key 'vendor'".
    vendor = invoice["vendor"]
    amount = invoice["amount"]

    # Step 3: "Have I seen this vendor before?"
    # `vendor in total_by_vendor` is True if the vendor is already a KEY in the dictionary.
    if vendor in total_by_vendor:
        # Yes -> UPDATE the existing key: take the old total, add this amount,
        # and store the result back under the same key.
        total_by_vendor[vendor] = total_by_vendor[vendor] + amount
    else:
        # No -> ADD a new key. The first invoice's amount becomes the starting total.
        # (We can't add to it first, because the key doesn't exist yet - that would
        #  raise a KeyError.)
        total_by_vendor[vendor] = amount

# After the loop, total_by_vendor looks like:
#   {"ABC Ltd": 755000, "XYZ Corp": 190000, "Delta Ltd": 25000}

# Step 4: loop through the dictionary and print one line per vendor.
# Looping over a dictionary gives you its KEYS (the vendor names),
# and total_by_vendor[vendor] looks up the matching total.
for vendor in total_by_vendor:
    print(vendor, total_by_vendor[vendor])

# ---------------------------------------------------------------------
# Stretch: find the vendor with the highest total
# ---------------------------------------------------------------------
# Idea: walk through every vendor and remember the "best so far".
# Whenever we find a bigger total, it replaces the best so far.
top_vendor = ""   # no vendor chosen yet (empty string)
top_total = 0     # start at 0 so any real total will be bigger

for vendor in total_by_vendor:
    # Is this vendor's total bigger than the best we've seen so far?
    if total_by_vendor[vendor] > top_total:
        # Yes -> this vendor becomes the new leader
        top_vendor = vendor
        top_total = total_by_vendor[vendor]
    # No -> do nothing, keep the current leader

# When the loop ends, top_vendor / top_total hold the overall winner.
print("Highest total:", top_vendor, top_total)


# =====================================================================
# Activity 2 - Approval queue
# Practises: a for loop, if / elif / else inside a loop, adding a new key
#            to a dictionary, building a list with append, counting with len
# =====================================================================

# print() with nothing inside prints an empty line - just to separate the outputs.
print()

# Step 1: create an empty list to collect the ids of invoices needing attention.
# It MUST be created BEFORE the loop. If it were inside the loop, it would be
# reset to [] on every pass and only the last invoice could ever end up in it.
escalated = []

# Step 2: loop through the invoices one at a time (same list as Activity 1).
for invoice in invoices:
    # Read the amount of the current invoice.
    amount = invoice["amount"]

    # Step 3: decide the approver and store it in the invoice as a NEW key "approver".
    # Python checks the conditions from top to bottom and runs ONLY the first one
    # that is True. That's why the biggest limit is checked first:
    # 550000 is also > 100000, so if we checked "> 100000" first it would wrongly
    # be given to the Manager.
    if amount > 500000:
        invoice["approver"] = "Finance Controller"
    elif amount > 100000:           # elif = "else if": only checked if the line above was False
        invoice["approver"] = "Manager"
    else:                           # else = everything left over (100000 or below)
        invoice["approver"] = "Standard Process"

    # Step 4: print one line per invoice in the form: id -> approver
    # print() separates its arguments with a space, giving e.g. "INV-102 -> Manager".
    print(invoice["id"], "->", invoice["approver"])

    # Step 5: if the approver is anything other than Standard Process,
    # add this invoice's id to the end of the escalated list.
    # != means "is not equal to".
    if invoice["approver"] != "Standard Process":
        escalated.append(invoice["id"])

# Step 6: the loop has finished (note: no indentation, so this runs only once).
# Print the whole list, then len() to count how many items it holds.
print("Escalated:", escalated)
print("Count:", len(escalated))
