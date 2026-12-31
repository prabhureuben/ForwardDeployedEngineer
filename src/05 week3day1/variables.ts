// ============================================================================
// variables.ts - declaring variables with types in TypeScript
// ============================================================================
// TypeScript is JavaScript with TYPES added. You write `name: type = value`,
// and the TypeScript compiler (tsc) checks that you never put the wrong
// kind of value into a variable. The types exist only while you write and
// check the code: when the file is compiled to JavaScript (or run with
// `node variables.ts`), the `: string`, `: number` and so on are removed.
//
// How to run this file (from this folder):
//   tsc --noEmit variables.ts   -> type-check only, creates no files
//   node variables.ts           -> run it (Node strips the types, no check)
//   tsc variables.ts            -> compile to variables.js ...
//   node variables.js           -> ... and run the compiled JavaScript
//
// Python comparison: like a Python type hint (`age: int = 30`), except that
// Python ignores hints at run time, while tsc refuses to compile code whose
// types are wrong.
// ============================================================================


// ---------------------------------------------------------------------------
// const - a variable that can never be reassigned
// ---------------------------------------------------------------------------
// `: string` is the type annotation: this variable holds text.
// Strings can use "double quotes", 'single quotes' or `backticks`.
// Because it is `const`, the line `firstname = "Jane";` would be an error.
// Use const by default; switch to let only when the value must change.
const firstname: string = "John Doe";


// ---------------------------------------------------------------------------
// let - a variable that CAN be reassigned later
// ---------------------------------------------------------------------------
// `: number` - TypeScript has ONE number type for both whole numbers and
// decimals (unlike Python, which has separate int and float).
// You may later write `age = 31;`, but `age = "thirty";` is a type error:
// the value can change, the type cannot.
let age: number = 30;

// Also a number: decimals use the same `number` type as 30 above.
// Note: 1000.50 is stored as 1000.5 - the trailing zero is not kept,
// so console.log(accountBalance) prints 1000.5.
let accountBalance: number = 1000.50;


// ---------------------------------------------------------------------------
// var - the OLD way to declare a variable (avoid it in new code)
// ---------------------------------------------------------------------------
// `: boolean` - only true or false (lowercase, unlike Python's True/False).
// var still works, but it has confusing rules: it ignores { } blocks
// (a var declared inside an `if` is visible outside it) and it can be
// declared twice with the same name. let and const fix both problems,
// so modern code uses only const and let.
var isStudent: boolean = true;

// ---------------------------------------------------------------------------
// null - "no value yet" (like Python's None)
// ---------------------------------------------------------------------------
// null means the variable deliberately holds nothing.
//
// No type annotation here, so TypeScript has to guess (infer) the type.
// From `null` alone it cannot tell what the variable is meant to hold, so
// it gives lastname the type `any` - which switches type checking OFF:
// later, `lastname = 5;` and `lastname = "Doe";` would both be accepted.
// That is why a variable that starts as null should get an annotation,
// like `email` below.
let lastname = null;
console.log(lastname); // Output: null

// `string | null` is a UNION type: the `|` means "or".
// email may hold a string OR null - nothing else.
//   email = "john@example.com";  -> OK (a string)
//   email = null;                -> OK
//   email = 5;                   -> error: number is not string or null
// Python equivalent: `email: str | None = None`.
// Typical use: a value you do not have yet, e.g. an optional form field.
let email: string | null = null;


// ---------------------------------------------------------------------------
// typeof - ask JavaScript, at run time, what kind of value a variable holds
// ---------------------------------------------------------------------------
// console.log prints to the terminal (like Python's print).
// typeof returns the type's name as a string. These outputs come from the
// actual VALUES while the program runs - the annotations above have already
// been removed by then - and they match the types we declared.
console.log(typeof firstname); // Output: string
console.log(typeof age); // Output: number
console.log(typeof accountBalance); // Output: number   (decimals are "number" too)
console.log(typeof isStudent); // Output: boolean
// typeof null gives "object", NOT "null". This is a famous bug from the very
// first version of JavaScript (1995) that was never fixed, because fixing it
// would break old websites. To test for null, compare directly instead:
//   if (lastname === null) { ... }
console.log(typeof lastname); // Output: object (null is a special case)
