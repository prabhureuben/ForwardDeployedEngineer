// ============================================================================
// fetch-public-api.ts - calling web APIs with fetch, async and await
// ============================================================================
// Two examples of the same idea:
//   getPost()     -> a PUBLIC API on the internet (jsonplaceholder)
//   getInvoices() -> OUR OWN FastAPI invoice API, running on this computer
//
// Python comparison: fetch(url) does the job of requests.get(url).
//
// getInvoices() needs the API to be running first, in a SECOND terminal:
//   cd "src\04 week2day2"
//   uvicorn main:app --reload
// Then run this file (from its own folder):  node fetch-public-api.ts
//
// If the API is not running, you get "fetch failed ... ECONNREFUSED": nothing
// is listening on port 8000, so the connection was refused.
// ============================================================================


// ---------------------------------------------------------------------------
// interface Post - the shape of the JSON that jsonplaceholder returns
// ---------------------------------------------------------------------------
interface Post {
    userId: number;   // who wrote the post
    id: number;       // the post's own number (the 1 in /posts/1)
    title: string;
    body: string;
}

// async - function to run async code in a synchronous way
// await - keyword to wait for the promise to resolve or reject
// promise - an object that represents the eventual completion (or failure) of an asynchronous operation and its resulting value
//
// In other words: a network call takes time, so fetch() returns a Promise
// ("the answer will come later") straight away. `await` pauses THIS function
// until the answer arrives; the rest of the program is not blocked.
// `await` inside a function is allowed only if the function is marked `async`,
// and an async function always returns a Promise itself.


// ---------------------------------------------------------------------------
// getPost - fetch one post from a public API
// ---------------------------------------------------------------------------
// NOTE: this function is defined but never called, so it prints nothing.
// Add the line `getPost();` to run it.
async function getPost(){
    // With no other options, fetch sends a GET request.
    // `response` holds the status and headers; the body is read separately.
    const response = await fetch('https://jsonplaceholder.typicode.com/posts/1');

    // true for any status from 200 to 299. fetch does NOT throw an error for
    // 404 or 500, so real code should check response.ok before using the data.
    console.log(response.ok);

    // The HTTP status code: 200 = OK, 404 = not found, 500 = server error.
    console.log(response.status);

    // Headers describe the response. Content-Type says what the body is,
    // e.g. application/json; charset=utf-8
    console.log(response.headers.get('Content-Type'));

    // json() reads the body and turns the JSON text into an object. It needs
    // its own `await`, because the body may still be arriving.
    // `: Post` helps tsc check our code, but nothing checks the real data at
    // run time (unlike a Pydantic model).
    const data: Post = await response.json();
    console.log(data);
}

// Calling the function BEFORE its definition works: `function` declarations
// are "hoisted", meaning JavaScript knows them before the first line runs.
getInvoices();
getPost();


// ---------------------------------------------------------------------------
// getInvoices - fetch all invoices from our own FastAPI app
// ---------------------------------------------------------------------------
async function getInvoices(){
    // localhost = this computer, 8000 = uvicorn's default port,
    // /invoices = the endpoint defined with @app.get("/invoices") in main.py.
    // If the server is not running, the error happens on this line. There is
    // no try/catch here, so the program stops and prints the error.
    const response = await fetch('http://localhost:8000/invoices');
    console.log(response.ok);

    // Read the body and print it in one step: an array of invoice objects.
    // No interface is used here, so TypeScript does not know their shape.
    console.log(await response.json());
   
}

// Output of getInvoices() when the API is running (first invoice only):
// true
// [
//   {
//     invoice_id: 'INV-101',
//     vendor_name: 'ABC Ltd',
//     amount: 85000,
//     status: 'PENDING'
//   },
//   ...
// ]
