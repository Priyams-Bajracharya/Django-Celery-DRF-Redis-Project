# JavaScript Essentials (for React/Next.js)

JavaScript is what makes a web page *do* things: react to clicks, remember values, and talk to your Django server.

## 1. Variables
A variable is a labelled box that holds a value.
- `const`: the box is filled once and never swapped. Use this by default.
- `let`: the box can be changed later.
```js
const name = "Priyams"
let count = 0
count = count + 1
```

## 2. Types
Every value has a kind. Text goes in quotes, numbers don't.
```js
"text"        // string: words
42, 3.14      // number
true, false   // boolean: yes/no
null          // empty on purpose
undefined     // no value yet (box exists, nothing inside)
[1, 2, 3]     // array: an ordered list
{ a: 1 }      // object: labelled things
```

## 3. Template strings
Backticks let you put a variable inside text using `${ }`.
```js
const msg = `Hello ${name}, count is ${count}`
```

## 4. Conditions
Code that chooses a path.
- Always use `===` to compare (`=` stores a value, `===` asks "are these equal?").
- `&&` means and, `||` means or, `!` means not.
- The ternary `? :` is a one-line if/else. You will see it constantly in React.
```js
if (count > 5) { /* big */ } else { /* small */ }
count > 5 ? "big" : "small"
a === b
```

## 5. Functions
A function is a recipe you can run again and again. It takes inputs and can return an output.
An arrow function `=>` is a shorter way to write one. React uses arrows everywhere.
```js
function add(a, b) { return a + b }
const add = (a, b) => a + b
```

## 6. Objects
An object groups labelled values, like one order slip with fields.
- Dot reads or changes a field.
- Destructuring pulls fields out into their own variables.
- Spread `...` copies an object, and you can override fields. React needs this because we never change state in place, we make a changed copy.
```js
const user = { name: "Priyams", age: 22 }
user.name
user.age = 23
const { name, age } = user
const copy = { ...user, age: 24 }
```

## 7. Arrays
An array is an ordered list.
- `map`: makes a **new list** with every item changed. Same length. This draws lists on screen.
- `filter`: makes a **new list** keeping only items that pass a test. Shorter or equal length.
- `find`: gives back the **first** matching item.
```js
const nums = [1, 2, 3]
nums[0]                        // first item (counting starts at 0)
nums.push(4)                   // add to the end
nums.map(n => n * 2)           // [2, 4, 6]
nums.filter(n => n > 1)        // [2, 3]
nums.find(n => n === 2)        // 2
const [first, second] = nums   // destructuring
const more = [...nums, 5]      // spread
```

## 8. Optional chaining
Asking for a field of something that doesn't exist crashes. `?.` says "only go further if it exists, otherwise give undefined". `??` gives a default only when the value is null or undefined.
```js
user?.address?.city
value ?? "default"
```

## 9. Modules
Each file is a separate kitchen. `export` puts something on the counter, `import` takes it into another file.
- `export default`: one main thing per file, imported without braces.
- `export const`: named things, imported with braces.
```js
// math.js
export const add = (a, b) => a + b
export default function main() {}

// another file
import main, { add } from "./math"
```

## 10. JSON
JSON is how data travels between browser and Django: plain text that looks like an object.
- `stringify`: object to text (before sending).
- `parse`: text to object (after receiving).
```js
JSON.stringify({ a: 1 })
JSON.parse('{"a":1}')
```

## 11. Async: await and fetch
Some things take time, like asking Django. JavaScript doesn't freeze the screen while waiting.
- `fetch(url)` sends the request. It returns a **promise**, meaning "an answer will arrive later".
- `await` pauses *this function* until the answer arrives. It only works inside a function marked `async`.
- `res.ok` is true when the status is 200-299. `res.json()` turns the body into an object.
```js
async function getJob(id) {
  const res = await fetch(`http://127.0.0.1:8001/api/questions/${id}/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error("Request failed")
  return await res.json()
}
```
Sending data (POST): the method, a header saying "this is JSON", and the body as text.
```js
await fetch(url, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ text: "hi" }),
})
```

## 12. Errors
Network calls fail. `try` runs the risky code and `catch` handles the failure so the page doesn't break. `throw` raises an error yourself, like `raise` in Python.
```js
try {
  const data = await getJob(5)
} catch (e) {
  console.log(e.message)
}
```