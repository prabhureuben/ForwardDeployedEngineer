// ============================================================================
// interface.ts - describing the SHAPE of an object with an interface
// ============================================================================
// In objects-arrays.ts TypeScript GUESSED (inferred) the invoice's type from
// its values. Here we write the shape down ourselves, with a name, so it can
// be reused and checked everywhere.
//
// An interface is a contract: "an object of this type must have exactly
// these properties, with these types".
//
// Python comparison: very close to a Pydantic model (class Invoice(BaseModel))
// in our FastAPI code - with one big difference: an interface is checked only
// by tsc while you write the code, and is REMOVED when the file runs. Pydantic
// validates real data at run time; an interface never does.
//
// Run it (from this folder):  tsc --noEmit interface.ts   then   node interface.ts
// ============================================================================


// ---------------------------------------------------------------------------
// export - share these interfaces with other files (this file is a MODULE)
// ---------------------------------------------------------------------------
// A file with no import or export is treated as a plain SCRIPT, and every
// script in the project shares ONE global scope. objects-arrays.ts already
// declares `const invoice`, so as a script this file would get:
//   Cannot redeclare block-scoped variable 'invoice'.
// A file that exports anything is a MODULE instead, with its own private
// scope, so each file can have its own `invoice`.
//
// Here the `export` keyword in front of each interface does two jobs:
//   1. it makes this file a module (so an `export {};` line is not needed)
//   2. it lets other files use the interfaces. functions.ts does:
//        import type { Invoice } from "./interface.ts";
// Anything WITHOUT `export` (like `const invoice` below) stays private.
//
// Python comparison: like `from models import Invoice` in our FastAPI code,
// where models.py defines the shapes and main.py / service.py import them.


// ---------------------------------------------------------------------------
// interface Invoice - the shape of a whole invoice
// ---------------------------------------------------------------------------
// Syntax: `interface Name { property: type; ... }`
//   - each line is `name: type;` (semicolons, not the commas used in objects)
//   - interface names start with a Capital letter by convention
//   - this contains no data; it only describes data
export interface Invoice{
    invoicenumber: string;
    invoicedate: string;
    customer: string;
    // Invoiceitem[] = "an array of Invoiceitem objects".
    // Using Invoiceitem before it is defined (below) is fine: TypeScript
    // reads every type in the file before checking anything.
    items: Invoiceitem[];
    totalamount: number;
}

// ---------------------------------------------------------------------------
// interface Invoiceitem - the shape of ONE line item
// ---------------------------------------------------------------------------
// Splitting it out gives the item shape its own name, so it can be reused
// (e.g. a function that takes a single Invoiceitem) - the same idea as a
// nested Pydantic model. Exported too, so other files can use it.
export interface Invoiceitem{
    itemName: string;
    quantity: number;
    price: number;
}


// ---------------------------------------------------------------------------
// Creating an object that follows the interface
// ---------------------------------------------------------------------------
// `: Invoice` tells TypeScript: "check this object against the Invoice
// contract". tsc then reports an error if:
//   - a property is missing     (leave out totalamount
//                                -> "Property 'totalamount' is missing")
//   - an extra property appears (add discount: 5
//                                -> "'discount' does not exist in type 'Invoice'")
//   - a type is wrong           (quantity: "two"
//                                -> "Type 'string' is not assignable to type 'number'")
// The items inside the array are checked against Invoiceitem too.
const invoice: Invoice = {
    invoicenumber: "INV-001",     // key: value pairs, separated by commas
    invoicedate: "2024-06-15",    // a date stored as plain text (a string)
    customer: "John Doe",
    items: [
        { itemName: "Item 2", quantity: 2, price: 10 },
        { itemName: "Item 3", quantity: 1, price: 20 }
    ],
    totalamount: 40
};

// Prints the WHOLE object (the interface itself has vanished at run time):
// {
//   invoicenumber: 'INV-001',
//   invoicedate: '2024-06-15',
//   customer: 'John Doe',
//   items: [
//     { itemName: 'Item 2', quantity: 2, price: 10 },
//     { itemName: 'Item 3', quantity: 1, price: 20 }
//   ],
//   totalamount: 40
// }
// To print only INV-001, log one property instead: console.log(invoice.invoicenumber);
console.log(invoice);
