// ============================================================================
// scenario2-validation.ts - separating good invoice data from bad
// ============================================================================
// Interfaces are removed when the code runs, so they cannot check data that
// arrives from outside. We have to check it ourselves, at run time.
// (In Python, Pydantic did this job for us.)
//
// Run it (from this folder):  node scenario2-validation.ts
// ============================================================================

interface InvoiceItem {
    itemName: string;
    quantity: number;
    price: number;
}

interface Invoice {
    invoiceNumber: string;
    customer: string;
    totalAmount: number;
    items: InvoiceItem[];
}


// ---------------------------------------------------------------------------
// Sample data from the partner team: 3 valid records, 5 broken ones
// ---------------------------------------------------------------------------
// `unknown` = "this could be anything". TypeScript will not let us use an
// unknown value until we have checked it. (`any` would switch checking off.)
const records: unknown[] = [
    {
        invoiceNumber: "INV-201", customer: "ABC Ltd", totalAmount: 1100,
        items: [
            { itemName: "Keyboard", quantity: 2, price: 300 },
            { itemName: "Mouse", quantity: 1, price: 500 },
        ],
    },
    {
        invoiceNumber: "INV-202", customer: "XYZ Corp", totalAmount: 9000,
        items: [{ itemName: "Monitor", quantity: 1, price: 9000 }],
    },
    {
        invoiceNumber: "INV-203", customer: "Nova Inc", totalAmount: 250,
        items: [{ itemName: "Cable", quantity: 5, price: 50 }],
    },
    // Broken: customer is missing
    {
        invoiceNumber: "INV-204", totalAmount: 400,
        items: [{ itemName: "Webcam", quantity: 1, price: 400 }],
    },
    // Broken: totalAmount is a string
    {
        invoiceNumber: "INV-205", customer: "Delta Ltd", totalAmount: "1500",
        items: [{ itemName: "Headset", quantity: 1, price: 1500 }],
    },
    // Broken: items is null
    { invoiceNumber: "INV-206", customer: "Sigma Systems", totalAmount: 700, items: null },
    // Broken: two problems inside the second item
    {
        invoiceNumber: "INV-207", customer: "ABC Ltd", totalAmount: 800,
        items: [
            { itemName: "Desk lamp", quantity: 1, price: 600 },
            { itemName: "Bulb", quantity: "two" },
        ],
    },
    // Broken: not an object at all
    "INV-208",
];


// ---------------------------------------------------------------------------
// Small checking helpers
// ---------------------------------------------------------------------------

// `value is Record<string, unknown>` makes this a TYPE GUARD: when it returns
// true, TypeScript treats the value as an object whose fields are unknown.
// typeof null and typeof [] are both "object" in JavaScript, so exclude them.
function isObject(value: unknown): value is Record<string, unknown> {
    return typeof value === "object" && value !== null && !Array.isArray(value);
}

// Checks one field and returns a list with no error or one error.
// `path` is the field's name as shown in the message, e.g. "items[1].quantity".
function checkField(value: unknown, type: "string" | "number", path: string): string[] {
    if (value === undefined) {   // reading a missing field gives undefined
        return [`${path} is missing (expected a ${type})`];
    }
    if (typeof value !== type) {
        // JSON.stringify shows text in quotes, so "1500" and 1500 look different.
        return [`${path} must be a ${type}, but got ${JSON.stringify(value)}`];
    }
    // NaN and Infinity have the type "number" but are useless as amounts.
    if (type === "number" && !Number.isFinite(value)) {
        return [`${path} must be a normal number, but got ${value}`];
    }
    return [];
}


// ---------------------------------------------------------------------------
// getErrors - every reason why a record is not a valid invoice
// ---------------------------------------------------------------------------
// An empty list means the record is valid. All problems are collected, not
// just the first, so the partner team can fix everything in one go.
function getErrors(record: unknown): string[] {
    if (!isObject(record)) {
        return [`record must be an object, but got ${JSON.stringify(record)}`];
    }

    // `...` copies the results of each check into one list.
    const errors = [
        ...checkField(record.invoiceNumber, "string", "invoiceNumber"),
        ...checkField(record.customer, "string", "customer"),
        ...checkField(record.totalAmount, "number", "totalAmount"),
    ];

    if (record.items === undefined) {
        errors.push("items is missing (expected an array)");
    } else if (!Array.isArray(record.items)) {
        errors.push(`items must be an array, but got ${JSON.stringify(record.items)}`);
    } else {
        // Array.isArray gives any[]; unknown[] makes us check each item.
        const items: unknown[] = record.items;
        // entries() gives [index, value] pairs, like Python's enumerate().
        for (const [index, item] of items.entries()) {
            const path = `items[${index}]`;
            if (!isObject(item)) {
                errors.push(`${path} must be an object, but got ${JSON.stringify(item)}`);
                continue;   // nothing to look inside, go to the next item
            }
            errors.push(
                ...checkField(item.itemName, "string", `${path}.itemName`),
                ...checkField(item.quantity, "number", `${path}.quantity`),
                ...checkField(item.price, "number", `${path}.price`),
            );
        }
    }
    return errors;
}


// ---------------------------------------------------------------------------
// isInvoice - the type guard
// ---------------------------------------------------------------------------
// After `if (isInvoice(record))`, TypeScript treats record as an Invoice, with
// no casting (`record as Invoice`). TypeScript trusts our answer, so
// getErrors() must check every field of the interface.
function isInvoice(record: unknown): record is Invoice {
    return getErrors(record).length === 0;
}


// ---------------------------------------------------------------------------
// Separate the records, then print both lists
// ---------------------------------------------------------------------------
interface RejectedRecord {
    record: unknown;
    reasons: string[];
}

const validInvoices: Invoice[] = [];
const rejectedRecords: RejectedRecord[] = [];

for (const record of records) {
    if (isInvoice(record)) {
        validInvoices.push(record);   // allowed: record is an Invoice here
    } else {
        rejectedRecords.push({ record, reasons: getErrors(record) });
    }
}

console.log(`===== Valid invoices (${validInvoices.length}) =====`);
for (const invoice of validInvoices) {
    console.log(`${invoice.invoiceNumber}: ${invoice.customer}, total ${invoice.totalAmount}`);
    for (const item of invoice.items) {
        console.log(`    ${item.itemName}: ${item.quantity} x ${item.price}`);
    }
}

console.log(`\n===== Rejected records (${rejectedRecords.length}) =====`);
for (const { record, reasons } of rejectedRecords) {
    console.log(JSON.stringify(record));
    for (const reason of reasons) {
        console.log(`    - ${reason}`);
    }
}
