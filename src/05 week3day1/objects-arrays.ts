// ============================================================================
// objects-arrays.ts - grouping data with objects and arrays
// ============================================================================
// OBJECT : a group of named values,   { key: value, key: value }
//          -> like a Python dict, but you read it with a dot: invoice.customer
// ARRAY  : an ordered list of values, [ value, value ]
//          -> like a Python list, numbered from 0
//
// Objects and arrays can be nested inside each other. Here an invoice
// OBJECT holds an `items` ARRAY, and each item is itself an OBJECT -
// the same shape as the JSON our FastAPI invoice API returns.
//
// Run it (from this folder):  node objects-arrays.ts
// ============================================================================


//object groups

// ---------------------------------------------------------------------------
// An object literal: the { } builds the object right here in the code.
// ---------------------------------------------------------------------------
// There are no type annotations, so TypeScript INFERS the type from the
// values. Hover over `invoice` in VS Code to see it:
//   {
//     invoicenumber: string;
//     invoicedate: string;
//     customer: string;
//     items: { itemName: string; quantity: number; price: number }[];
//     totalamount: number;
//   }
// `{ ... }[]` means "an array of objects with that shape".
// From now on TypeScript holds the object to this shape (see the bottom).
const invoice = {
    invoicenumber: "INV-001",     // key: value pairs, separated by commas
    invoicedate: "2024-06-15",    // a date stored as plain text (a string)
    customer: "John Doe",

    // An ARRAY of OBJECTS: one object per line item on the invoice.
    items: [
        { itemName: "Item 2", quantity: 2, price: 10.0 },  // index 0
        { itemName: "Item 3", quantity: 1, price: 20.0 },  // index 1
    ],                            // a comma after the last entry is allowed

    totalamount: 40.0,            // 2 x 10.0 + 1 x 20.0 = 40.0
};


// ---------------------------------------------------------------------------
// Reading values
// ---------------------------------------------------------------------------
//Accessing arrary of objects and properties

// Dot notation: object.key
console.log(invoice.invoicenumber); // Output: INV-001

// Chain the steps, left to right:
//   invoice.items     -> the array
//   .items[0]         -> its FIRST element (arrays start at 0, like Python)
//   .items[0].itemName -> that object's itemName
console.log(invoice.items[0].itemName); // Output: Item 2

// JavaScript has one number type, and it does not keep a trailing ".0":
// 40.0 and 40 are the same number, so it prints 40.
console.log(invoice.totalamount); // Output: 40

// Logging the whole object prints every key and the nested array.
// Node shows strings in 'single quotes' and spreads it over several lines:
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
console.log(invoice);


// ---------------------------------------------------------------------------
// Changing values
// ---------------------------------------------------------------------------
//Modifying object properties

// `invoice` is const, yet we can change it. Why?
// const only stops the VARIABLE from pointing at a different object:
//   invoice = { ... };          -> error: cannot assign to a const
// The object's CONTENTS can still be changed:
//   invoice.totalamount = 50.0; -> allowed
//
// TypeScript still checks every change against the inferred shape:
//   invoice.totalamount = "fifty";  -> error: string is not a number
//   invoice.discount = 5;           -> error: property 'discount' does not exist
//
// Note: this only changes the total. TypeScript does not know the total
// should equal the sum of the items, so they now disagree (50 vs 40).
invoice.totalamount = 50.0;
console.log(invoice.totalamount); // Output: 50