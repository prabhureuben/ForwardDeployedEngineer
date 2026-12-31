// ============================================================================
// scenario1-dashboard.ts - a report built from our invoice API
// ============================================================================
// 1. Start the API in a separate terminal and leave it running:
//      cd "src\04 week2day2"
//      uvicorn main:app --reload
// 2. Run this file (from its own folder):  node scenario1-dashboard.ts
// ============================================================================

import { createInterface } from "node:readline/promises";

const API_URL = "http://localhost:8000/invoices";

// The shape our FastAPI app returns (the same fields as Invoice in models.py).
// The API has no "customer" field, so vendor_name is the customer here.
interface Invoice {
    invoice_id: string;
    vendor_name: string;
    amount: number | null;   // null = no amount entered yet (e.g. INV-103)
    status: string;
}


// ---------------------------------------------------------------------------
// Calling the API
// ---------------------------------------------------------------------------
async function fetchInvoices(): Promise<Invoice[]> {
    const response = await fetch(API_URL);
    // fetch does not throw for 404 or 500, so check the status ourselves.
    if (!response.ok) {
        throw new Error(`The API answered with status ${response.status}`);
    }
    return response.json();
}

// Returns null when the invoice does not exist. That is a normal answer to a
// lookup, not a failure, so it does not throw an error.
async function fetchInvoice(invoiceId: string): Promise<Invoice | null> {
    // encodeURIComponent makes any typed text safe to put inside a URL.
    const response = await fetch(`${API_URL}/${encodeURIComponent(invoiceId)}`);
    if (response.status === 404) {
        return null;
    }
    if (!response.ok) {
        throw new Error(`The API answered with status ${response.status}`);
    }
    return response.json();
}


// ---------------------------------------------------------------------------
// Calculations - each function answers one question from the report
// ---------------------------------------------------------------------------

// `??` means "use the right side if the left is null": no amount counts as 0.
function getTotalRevenue(invoices: Invoice[]): number {
    let total = 0;
    for (const invoice of invoices) {
        total += invoice.amount ?? 0;
    }
    return total;
}

// Returns null if no invoice has an amount (for example, an empty list).
function getHighestInvoice(invoices: Invoice[]): Invoice | null {
    let highest: Invoice | null = null;
    let highestAmount = -Infinity;   // lower than any real amount
    for (const invoice of invoices) {
        if (invoice.amount !== null && invoice.amount > highestAmount) {
            highest = invoice;
            highestAmount = invoice.amount;
        }
    }
    return highest;
}

// A Set keeps each value once, like Python's set. [...set] makes it an array.
function getCustomers(invoices: Invoice[]): string[] {
    return [...new Set(invoices.map((invoice) => invoice.vendor_name))];
}

// A Map is like a Python dict: customer name -> that customer's invoices.
function groupByCustomer(invoices: Invoice[]): Map<string, Invoice[]> {
    const groups = new Map<string, Invoice[]>();
    for (const invoice of invoices) {
        const group = groups.get(invoice.vendor_name);
        if (group) {
            group.push(invoice);
        } else {
            groups.set(invoice.vendor_name, [invoice]);   // first one: new group
        }
    }
    return groups;
}


// ---------------------------------------------------------------------------
// Printing
// ---------------------------------------------------------------------------
function formatAmount(amount: number | null): string {
    return amount === null ? "no amount" : amount.toLocaleString("en-US");   // 85,000
}

function printReport(invoices: Invoice[]): void {
    const highest = getHighestInvoice(invoices);

    console.log("===== Invoice Dashboard =====");
    console.log(`Total invoices  : ${invoices.length}`);
    console.log(`Total revenue   : ${formatAmount(getTotalRevenue(invoices))}`);
    if (highest) {
        console.log(`Highest invoice : ${highest.invoice_id}, ${highest.vendor_name}, ${formatAmount(highest.amount)}`);
    } else {
        console.log("Highest invoice : none");
    }

    console.log("\nCustomers:");
    for (const customer of getCustomers(invoices)) {
        console.log(`  - ${customer}`);
    }

    console.log("\nInvoices by customer:");
    // Looping over a Map gives [key, value] pairs, like dict.items() in Python.
    for (const [customer, group] of groupByCustomer(invoices)) {
        console.log(`  ${customer} (${group.length})`);
        for (const invoice of group) {
            console.log(`    ${invoice.invoice_id}: ${formatAmount(invoice.amount)} [${invoice.status}]`);
        }
    }
}


// ---------------------------------------------------------------------------
// Looking up one invoice, until the user presses Enter on an empty line
// ---------------------------------------------------------------------------
async function lookUpInvoices(): Promise<void> {
    const rl = createInterface({ input: process.stdin, output: process.stdout });
    const question = "\nInvoice number to look up (or just Enter to quit): ";

    try {
        // Our ids are upper case, so "inv-101" is turned into "INV-101".
        let invoiceId = (await rl.question(question)).trim().toUpperCase();
        while (invoiceId !== "") {
            const invoice = await fetchInvoice(invoiceId);
            if (invoice) {
                console.log(`${invoice.invoice_id}: ${invoice.vendor_name}, ${formatAmount(invoice.amount)} [${invoice.status}]`);
            } else {
                console.log(`Sorry, we could not find invoice "${invoiceId}". Please check the number and try again.`);
            }
            invoiceId = (await rl.question(question)).trim().toUpperCase();
        }
    } finally {
        rl.close();   // always runs, even after an error, so the program can end
    }
}


// ---------------------------------------------------------------------------
// Main program
// ---------------------------------------------------------------------------
try {
    printReport(await fetchInvoices());
    await lookUpInvoices();
} catch (error) {
    // fetch throws a TypeError when it cannot connect to the server at all.
    if (error instanceof TypeError && error.message === "fetch failed") {
        console.error(`Could not reach ${API_URL}. Is uvicorn running on port 8000?`);
    } else {
        console.error("Something went wrong:", error);
    }
    process.exitCode = 1;   // tells the terminal that the program failed
}
