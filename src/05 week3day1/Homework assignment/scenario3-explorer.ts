// ============================================================================
// scenario3-explorer.ts - a command-line tool for a public API
// ============================================================================
// Run it (from this folder), with a keyword of your choice:
//   node scenario3-explorer.ts dolorem
//   node scenario3-explorer.ts              -> uses the default keyword
//
// The posts are made-up Latin text, so choose a Latin word.
// ============================================================================

const BASE_URL = "https://jsonplaceholder.typicode.com";
const TIMEOUT_MS = 5000;   // give up after 5 seconds
const DEFAULT_KEYWORD = "voluptate";

// The API sends more fields than this; we list only the ones we use.
interface User {
    id: number;
    name: string;
}

interface Post {
    userId: number;   // matches User.id: this is how we combine the two lists
    id: number;
    title: string;
    body: string;
}

// One user together with all of their posts.
interface UserWithPosts {
    user: User;
    posts: Post[];
}


// ---------------------------------------------------------------------------
// fetchList - fetch one endpoint, with a timeout
// ---------------------------------------------------------------------------
// <T> is a GENERIC: a type chosen by the caller. fetchList<User>("/users")
// returns User[], and fetchList<Post>("/posts") returns Post[].
async function fetchList<T>(path: string): Promise<T[]> {
    // AbortSignal.timeout cancels the request when the time is up, and the
    // `await` then throws an error named "TimeoutError".
    const response = await fetch(BASE_URL + path, { signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!response.ok) {
        throw new Error(`${path} answered with status ${response.status}`);
    }
    return response.json();
}


// ---------------------------------------------------------------------------
// Combining and answering the questions
// ---------------------------------------------------------------------------
function combine(users: User[], posts: Post[]): UserWithPosts[] {
    return users.map((user) => ({
        user,
        posts: posts.filter((post) => post.userId === user.id),
    }));
}

// Returns a list, because several users can share first place.
function getTopWriters(usersWithPosts: UserWithPosts[]): UserWithPosts[] {
    const mostPosts = Math.max(...usersWithPosts.map((entry) => entry.posts.length));
    return usersWithPosts.filter((entry) => entry.posts.length === mostPosts);
}

function getAverageTitleLength(posts: Post[]): number {
    if (posts.length === 0) {
        return 0;   // avoid dividing by zero
    }
    let total = 0;
    for (const post of posts) {
        total += post.title.length;
    }
    return total / posts.length;
}

// Upper and lower case are treated the same. Like Python's `in`, includes()
// also finds the keyword inside a longer word.
function findPostsWithKeyword(posts: Post[], keyword: string): Post[] {
    return posts.filter((post) => post.body.toLowerCase().includes(keyword.toLowerCase()));
}


// ---------------------------------------------------------------------------
// Printing the answers
// ---------------------------------------------------------------------------
function printAnswers(usersWithPosts: UserWithPosts[], keyword: string): void {
    console.log("===== Most posts =====");
    const topWriters = getTopWriters(usersWithPosts);
    if (topWriters.length > 1) {
        console.log(`${topWriters.length} users are tied for first place:`);
    }
    for (const { user, posts } of topWriters) {
        console.log(`  ${user.name}: ${posts.length} posts`);
    }

    console.log("\n===== Average post title length =====");
    for (const { user, posts } of usersWithPosts) {
        // toFixed(1) shows one decimal place.
        console.log(`  ${user.name}: ${getAverageTitleLength(posts).toFixed(1)} characters`);
    }

    console.log(`\n===== Users with "${keyword}" in a post body =====`);
    let found = false;
    for (const { user, posts } of usersWithPosts) {
        const matches = findPostsWithKeyword(posts, keyword);
        if (matches.length > 0) {
            found = true;
            console.log(`  ${user.name}: post ${matches.map((post) => post.id).join(", ")}`);
        }
    }
    if (!found) {
        console.log("  No users found. Try another keyword.");
    }
}


// ---------------------------------------------------------------------------
// Main program
// ---------------------------------------------------------------------------
// process.argv holds the command line: [0] node, [1] this file, [2] onwards
// what you typed. Joining the words allows a phrase; `||` covers empty text.
const keyword = process.argv.slice(2).join(" ").trim() || DEFAULT_KEYWORD;

try {
    // Both requests start at once, and Promise.all waits for both to finish.
    // Two separate `await fetchList(...)` lines would run one after the other.
    const [users, posts] = await Promise.all([
        fetchList<User>("/users"),
        fetchList<Post>("/posts"),
    ]);
    printAnswers(combine(users, posts), keyword);
} catch (error) {
    if (error instanceof Error && error.name === "TimeoutError") {
        console.error(`${BASE_URL} took longer than ${TIMEOUT_MS / 1000} seconds, so we gave up. Please try again.`);
    } else if (error instanceof TypeError && error.message === "fetch failed") {
        console.error(`Could not reach ${BASE_URL}. Check your internet connection.`);
    } else {
        console.error("Something went wrong:", error);
    }
    process.exitCode = 1;   // tells the terminal that the program failed
}
