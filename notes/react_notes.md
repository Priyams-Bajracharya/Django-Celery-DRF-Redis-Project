# React Essentials (for Next.js)

React builds a screen from small reusable pieces. You describe what the screen should look like for the current data, and React redraws it when the data changes.

Restaurant picture: the screen is the table the customer sees. Components are menu cards, and state is the notepad on the table.

## 1. Component and JSX
A component is a JavaScript function that returns what to show. The HTML-looking part is JSX.
- Names start with a **capital letter** and are used like a tag: `<Greeting />`.
- Return **one** outer piece (a `<div>` or an empty `<>...</>`).
- Use `{ }` to put a JavaScript value inside JSX.
- Use `className`, not `class`.
```jsx
function Greeting() {
  const name = "Priyams"
  return <h1 className="title">Hello {name}</h1>
}

function App() {
  return (
    <div>
      <Greeting />
      <Greeting />
    </div>
  )
}
```

## 2. Props
Props are the inputs to a component, like the details on an order slip. The parent passes them in, and the child only reads them. The child never changes its own props.
```jsx
function JobCard({ id, status }) {      // destructured props
  return <p>Job {id}: {status}</p>
}

<JobCard id={5} status="done" />        // text in quotes, everything else in { }
```
`children` is whatever you put between the tags:
```jsx
function Box({ children }) { return <div className="box">{children}</div> }
<Box><p>inside</p></Box>
```

## 3. State (useState)
State is the notepad: a value the component remembers. When it changes, React redraws the component.
- `useState(0)` gives a pair: the current value, and a function to change it.
- Never change state directly (`count = 5` does nothing). Always call the setter.
- For objects and arrays, make a **changed copy** with spread (`...`), not an in-place edit.
```jsx
import { useState } from "react"

function Counter() {
  const [count, setCount] = useState(0)
  return <button onClick={() => setCount(count + 1)}>Clicked {count}</button>
}

const [user, setUser] = useState({ name: "A", age: 20 })
setUser({ ...user, age: 21 })
const [items, setItems] = useState([])
setItems([...items, "new"])
```

## 4. Events
You pass a **function** (the recipe) to an event. Do not call it.
```jsx
<button onClick={handleClick}>Save</button>      // right: recipe
<button onClick={handleClick()}>Save</button>    // wrong: cooks it right now
<button onClick={() => remove(id)}>Delete</button> // when you need to pass a value
```
Common events: `onClick`, `onChange`, `onSubmit`.

## 5. Conditional rendering
Show different things depending on data.
```jsx
{status === "done" ? <p>Finished</p> : <p>Working...</p>}
{error && <p className="red">{error}</p>}      // show only if error has a value
if (loading) return <p>Loading...</p>          // early return
```

## 6. Lists and keys
Use `map` to turn an array into a list of components. Each item needs a unique `key` so React can tell items apart (use an id, not the index if the list can change).
```jsx
<ul>
  {jobs.map(job => (
    <li key={job.id}>{job.id}: {job.status}</li>
  ))}
</ul>
```

## 7. Forms (controlled inputs)
A controlled input keeps its text in state. The screen always shows what state says.
```jsx
function AskForm() {
  const [text, setText] = useState("")

  function handleSubmit(e) {
    e.preventDefault()          // stop the browser reloading the page
    console.log("sending", text)
    setText("")
  }

  return (
    <form onSubmit={handleSubmit}>
      <input value={text} onChange={e => setText(e.target.value)} />
      <button type="submit">Ask</button>
    </form>
  )
}
```
`e.target.value` is what is currently typed in the box.

## 8. Effects (useEffect)
An effect runs code **after** the screen is drawn, for things outside React: fetching data, timers, subscriptions.
The second argument (the dependency list) says when to run again:
- `[]` run once, when the component first appears.
- `[id]` run again whenever `id` changes.
- Return a function to clean up (stop a timer, close a connection).
```jsx
import { useEffect, useState } from "react"

function JobStatus({ id }) {
  const [job, setJob] = useState(null)

  useEffect(() => {
    const timer = setInterval(async () => {
      const res = await fetch(`/api/questions/${id}/`)
      if (res.ok) setJob(await res.json())
    }, 2000)
    return () => clearInterval(timer)    // cleanup: stop polling
  }, [id])

  if (!job) return <p>Loading...</p>
  return <p>{job.status}</p>
}
```
This is polling written by hand. Later TanStack Query does it for us, so treat this as understanding, not the final way.

## 9. Rules of hooks
Functions starting with `use` are hooks (`useState`, `useEffect`).
- Call them only at the **top** of a component, never inside `if`, loops or nested functions.
- Call them only inside components or other hooks.

## 10. Custom hooks
Your own `use...` function that bundles state and effects so many components can reuse them.
```jsx
function useCounter() {
  const [count, setCount] = useState(0)
  const increment = () => setCount(c => c + 1)
  return { count, increment }
}
const { count, increment } = useCounter()
```
`setCount(c => c + 1)` means "change based on the latest value". Use it when the new value depends on the old one.

## 11. Sharing data between components
- Child needs data: parent passes it as **props**.
- Parent needs to know what the child did: parent passes down a **function** as a prop and the child calls it.
- Many far-apart components need the same data (like the login token): use shared state (Context, or Jotai later), not props through every level.
```jsx
<AskForm onSubmitted={id => setJobId(id)} />
```

## 12. Mental model
1. State changes (click, typed text, data arrives).
2. React runs your component function again.
3. It compares the new JSX with the old and updates only what changed.

So a component must be a **pure picture of its data**: same props and state give the same screen.