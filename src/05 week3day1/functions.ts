// ============================================================================
// functions.ts - functions with typed parameters and return values
// ============================================================================
// A function SIGNATURE says what goes in and what comes out:
//
//     function name(param: Type, ...): ReturnType { ... }
//
// tsc checks every call against the signature: wrong arguments, or a
// returned value of the wrong shape, are errors before the code ever runs.
//
// Python comparison:
//     def get_invoice() -> Invoice:            # Python type hints
//     function getInvoice(): Invoice {         // TypeScript
//
// Run it (from this folder):  tsc --noEmit functions.ts   then   node functions.ts
// ============================================================================


// ---------------------------------------------------------------------------
// Import the Invoice shape from interface.ts - define it ONCE, reuse it
// ---------------------------------------------------------------------------
// FIX: the original file used `Invoice` without defining or importing it,
// so tsc reported "Cannot find name 'Invoice'". The interface lives in
// interface.ts (where it is marked `export`), and we import it here - the
// same way real projects keep their types in one file and import them
// everywhere. Change the interface in interface.ts and every file that
// imports it is checked against the new shape.
//
// Reading the line:
//   import type   -> we import only a TYPE, not code or data. The whole line
//                    is deleted when the file runs, so interface.ts is NOT
//                    executed (its console.log does not print here). Node
//                    needs the `type` keyword to know it can delete the line.
//   { Invoice }   -> the name(s) we want; must match an `export` in that file
//   "./interface.ts" -> the file: ./ means "this same folder"
//
// We do not import Invoiceitem: this file never writes that name itself.
// TypeScript still knows each item's shape through Invoice's `items` field.
//
// Because this file has an import, it is a MODULE (its own scope), so its
// `const invoice` cannot clash with the ones in the other files.
import type { Invoice } from "./interface.ts";


//function signature

// ---------------------------------------------------------------------------
// getInvoice - takes no input, returns an Invoice
// ---------------------------------------------------------------------------
// `()`        : no parameters
// `: Invoice` : the RETURN TYPE. tsc checks the returned object against the
//               Invoice interface - a missing or misspelt property here
//               would be an error.
// In a real app this would load the invoice from an API or a database.
function getInvoice(): Invoice{
    return {
        invoicenumber: "INV-002",
        invoicedate: "2024-06-16",
        customer: "Jane Smith",
        items: [
            { itemName: "Item A", quantity: 3, price: 15 },   // 3 x 15 = 45
            { itemName: "Item B", quantity: 2, price: 25 }    // 2 x 25 = 50
        ],
        totalamount: 95                                       // 45 + 50 = 95
    }

}


// ---------------------------------------------------------------------------
// printInvoice - takes an Invoice, returns nothing
// ---------------------------------------------------------------------------
// `invoice: Invoice` : a PARAMETER with a type. Calling printInvoice("hello")
//                      or printInvoice(42) would be a tsc error.
// `: void`           : the function returns nothing - it only prints
//                      (like a Python function with no return, -> None).
function printInvoice(invoice: Invoice): void {
    // `Text ${expression}` is a TEMPLATE STRING: backticks, and ${ } inserts
    // a value - the same idea as a Python f-string f"Text {expression}".
    console.log(`Invoice Number: ${invoice.invoicenumber}`);
    console.log(`Invoice Date: ${invoice.invoicedate}`);
    console.log(`Customer: ${invoice.customer}`);
    console.log("Items:");

    // FIX: the original printed the heading "Items:" but never printed the
    // items. `for (const item of invoice.items)` loops over the array, like
    // Python's `for item in invoice.items:`. TypeScript knows each `item`
    // is an Invoiceitem, so item.itemName, item.quantity, etc. are checked.
    for (const item of invoice.items) {
        const lineTotal = item.quantity * item.price;
        console.log(`  ${item.itemName}: ${item.quantity} x ${item.price} = ${lineTotal}`);
    }

    console.log(`Total Amount: ${invoice.totalamount}`);
}


//calling the function

// TypeScript infers that `invoice` is an Invoice from getInvoice's return
// type - no annotation needed. Passing it to printInvoice then type-checks.
const invoice = getInvoice();
printInvoice(invoice);

// Output:
// Invoice Number: INV-002
// Invoice Date: 2024-06-16
// Customer: Jane Smith
// Items:
//   Item A: 3 x 15 = 45
//   Item B: 2 x 25 = 50
// Total Amount: 95
