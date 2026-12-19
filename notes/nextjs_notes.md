# Next.js Essentials (App Router, v16)

React draws things inside one page. Next.js is the dining room around it: numbered tables (pages), signs between them (links), and a kitchen on the server.
Restaurant picture: browser = customer, Next.js server = head waiter at the front, Django = the back-office waiter, FastAPI = the specialist kitchen.

## 1. Create a project
```bash
pnpm create next-app@latest my-app
cd my-app
pnpm dev            # opens http://localhost:3000
```
Choose: TypeScript yes, Tailwind yes, App Router yes, `src/` folder (optional).

## 2. Folder = page
Inside `app/`, a folder is a web address, and `page.tsx` is what it shows.
```
app/
  layout.tsx            frame around everything (required at the root)
  page.tsx              /
  login/page.tsx        /login
  jobs/page.tsx         /jobs
  jobs/[id]/page.tsx    /jobs/5, /jobs/6 ...
```
```tsx
// app/login/page.tsx
export default function LoginPage() {
  return <h1>Login</h1>
}
```
A page is a React component with `export default`.

## 3. Dynamic routes: [id]
Square brackets are a slot that matches any value, like Django's `<str:job_id>/`.
In Next 16, `params` is a **Promise**, so you `await` it in a server page:
```tsx
// app/jobs/[id]/page.tsx
export default async function JobPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  return <h1>Job {id}</h1>
}
```
Other slots: `[...slug]` matches many parts (`/a/b/c`), `[[...slug]]` also matches none.

## 4. Search params (?q=hello)
```tsx
export default async function Page({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const { q } = await searchParams
  return <p>You searched {q}</p>
}
```

## 5. Layouts
A layout wraps every page in its folder and keeps its state when you move between those pages. `children` is the page inside it.
```tsx
// app/layout.tsx
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <nav>My app</nav>
        {children}
      </body>
    </html>
  )
}
```
A `layout.tsx` inside `app/jobs/` wraps only the `/jobs/...` pages.

## 6. Route groups and private folders
- `(auth)` in round brackets groups files **without** changing the address: `app/(auth)/login/page.tsx` is still `/login`. Useful to give login pages a different layout.
- `_components` with an underscore is ignored by routing, so you can keep helpers there.

## 7. Links and navigation
Use `Link` instead of `<a>`. It moves between pages without a full reload.
```tsx
import Link from 'next/link'
<Link href="/jobs/5">Open job 5</Link>
```
Moving from code (client components only):
```tsx
'use client'
import { useRouter, usePathname, useSearchParams, useParams } from 'next/navigation'

const router = useRouter()
router.push('/jobs')       // go to a page
router.replace('/login')   // go without a back-button entry
router.refresh()           // re-fetch the server parts of this page
const pathname = usePathname()   // "/jobs/5"
```
On the server (in a page), use `redirect`:
```tsx
import { redirect, notFound } from 'next/navigation'
if (!user) redirect('/login')
if (!job) notFound()               // shows the 404 page
```

## 8. Server components vs client components (the key idea)
Every component is a **server component** by default.
| | Server component (default) | Client component |
|---|---|---|
| Runs | on the server, before the page is sent | in the browser |
| Can | `await` data, read secrets, talk to databases | `useState`, `useEffect`, clicks, typing |
| Cannot | hooks, events like `onClick` | read server secrets |
| How | nothing needed | first line: `'use client'` |

Restaurant picture: a server component is food prepared in the kitchen and sent to the table ready. A client component is something at the table that reacts to the customer (a button, an input).

```tsx
'use client'
import { useState } from 'react'
export default function Counter() {
  const [n, setN] = useState(0)
  return <button onClick={() => setN(n + 1)}>{n}</button>
}
```
Rules of thumb:
- Keep pages as server components, and push `'use client'` down into small leaf pieces (a form, a button).
- A server component can render a client component. A client component can receive server components as `children`.
- Everything a client component imports becomes client code too.
- Never put secrets in client components. Anything in the browser can be read.

## 9. Fetching data
**In a server component**, just `await fetch`:
```tsx
export default async function JobsPage() {
  const res = await fetch(`${process.env.API_URL}/api/questions/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to load')
  const jobs = await res.json()
  return <ul>{jobs.map((j: any) => <li key={j.id}>{j.status}</li>)}</ul>
}
```
**In the browser** (for live data, polling, forms): use TanStack Query from a client component. That is the next topic for us.
Rule: data that doesn't change on screen = server component fetch. Data that updates while the user watches (job status, streaming) = client side.

## 10. Special files
| File | What it does |
|---|---|
| `page.tsx` | the page |
| `layout.tsx` | frame around pages |
| `loading.tsx` | shown while the page's data loads |
| `error.tsx` | shown if the page crashes (must be `'use client'`) |
| `not-found.tsx` | the 404 page for that folder |
| `route.ts` | an API endpoint (no screen) |
| `proxy.ts` | runs before every request (replaces `middleware.ts`) |
```tsx
// app/jobs/loading.tsx
export default function Loading() { return <p>Loading jobs...</p> }

// app/jobs/error.tsx
'use client'
export default function Error({ error, reset }: { error: Error; reset: () => void }) {
  return <div><p>Something broke: {error.message}</p><button onClick={reset}>Try again</button></div>
}
```

## 11. Route handlers (your own API endpoints)
`route.ts` exports a function named after the HTTP method. Useful as a **middleman** to Django so tokens stay hidden.
```ts
// app/api/health/route.ts
export async function GET() {
  return Response.json({ ok: true })
}
export async function POST(request: Request) {
  const body = await request.json()
  return Response.json({ got: body }, { status: 201 })
}
```
Address: `/api/health`.

## 12. Cookies and auth with Django JWT
Where to keep the token:
- **localStorage**: easy, but any script on the page can read it (risky).
- **httpOnly cookie**: JavaScript cannot read it, the browser sends it automatically. Safer, and it's the usual choice.
```ts
// app/api/login/route.ts  (Next.js talks to Django, stores the token)
import { cookies } from 'next/headers'

export async function POST(request: Request) {
  const { username, password } = await request.json()
  const res = await fetch(`${process.env.API_URL}/api/token/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
  if (!res.ok) return Response.json({ error: 'Bad login' }, { status: 401 })
  const { access } = await res.json()
  const jar = await cookies()                     // async in v16
  jar.set('access', access, { httpOnly: true, secure: true, sameSite: 'lax', path: '/' })
  return Response.json({ ok: true })
}
```
Reading it on the server: `const token = (await cookies()).get('access')?.value`.

## 13. proxy.ts (guard at the door)
Runs before a page is built. Good for "no token? go to /login".
```ts
// proxy.ts  (project root, next to app/)
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function proxy(request: NextRequest) {
  const token = request.cookies.get('access')
  if (!token) return NextResponse.redirect(new URL('/login', request.url))
  return NextResponse.next()
}

export const config = { matcher: ['/jobs/:path*', '/dashboard/:path*'] }
```
It is a quick door check, not full security. Django must still check the token on every API call.

## 14. Server Actions (forms without writing an API)
A function that runs on the server, called from a form.
```tsx
// app/jobs/actions.ts
'use server'
import { revalidatePath } from 'next/cache'

export async function addJob(formData: FormData) {
  const text = String(formData.get('text') ?? '')
  // call Django here ...
  revalidatePath('/jobs')      // refresh the /jobs page data
}
```
```tsx
// in a page
<form action={addJob}>
  <input name="text" />
  <button type="submit">Add</button>
</form>
```
Treat every action like a public API door: check the user and the input inside it.

## 15. Environment variables
Put them in `.env.local` (never commit it).
```
API_URL=http://127.0.0.1:8001
NEXT_PUBLIC_API_URL=http://127.0.0.1:8001
```
- No prefix: only the server can read them (secrets).
- `NEXT_PUBLIC_` prefix: sent to the browser, so it is **public**.
- Read with `process.env.API_URL`.
- Restart `pnpm dev` after changing `.env.local`.

## 16. Talking to Django: CORS and rewrites
If the browser calls Django directly, Django must allow it (CORS), or the browser blocks the reply.
Simpler: let Next.js forward calls, so the browser only talks to Next.js:
```ts
// next.config.ts
import type { NextConfig } from 'next'
const config: NextConfig = {
  async rewrites() {
    return [{ source: '/backend/:path*', destination: 'http://127.0.0.1:8001/:path*' }]
  },
}
export default config
```
Now `fetch('/backend/api/questions/')` is forwarded to Django.
Note: long streams (SSE) can be cut by some proxies, so test streaming separately.

## 17. Streaming (SSE) in the browser
Plain `fetch` can read a stream chunk by chunk (needed when you send a token header, because `EventSource` cannot set headers):
```tsx
'use client'
async function ask(text: string, token: string, onPiece: (s: string) => void) {
  const res = await fetch('/backend/api/ask/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify({ text }),
  })
  if (!res.ok || !res.body) throw new Error('stream failed')
  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    onPiece(decoder.decode(value, { stream: true }))   // split on blank lines, read event:/data: yourself
  }
}
```
You already know the piece format (`event:` line, `data:` line, blank line ends a piece).

## 18. Styling
- **Tailwind**: small classes on elements: `<div className="p-4 bg-gray-100 rounded">`.
- Global CSS is imported once in `app/layout.tsx`.
- **shadcn/ui**: copy-in ready-made components (button, input, dialog) built with Tailwind. `pnpm dlx shadcn@latest add button`.

## 19. Images, fonts, metadata
```tsx
import Image from 'next/image'
<Image src="/logo.png" alt="Logo" width={120} height={40} />   // files in public/ start with /

import { Inter } from 'next/font/google'
const inter = Inter({ subsets: ['latin'] })                    // use inter.className on <body>

// metadata: tab title and description (server files only)
export const metadata = { title: 'Job Tracker', description: 'Track your jobs' }
```

## 20. Caching in one paragraph
In v15 and later, `fetch` is **not cached by default**, so server pages fetch fresh data. Caching is something you turn on deliberately (v16 uses `'use cache'` for that). While learning, assume "fresh every time".

## 21. Common mistakes
- `useState` or `onClick` in a server component: add `'use client'`.
- Forgetting `await params` in v16: gives a Promise, not the value.
- Putting secrets in `NEXT_PUBLIC_` variables: they are public.
- Using `<a href>` for internal links: use `Link`.
- Changing `.env.local` and not restarting the dev server.
- Fetching your own Next.js API from a server component: call the function directly.
- Hydration error ("text didn't match"): the server and the browser drew different HTML, often from `Date.now()`, `Math.random()` or `window` used while rendering.

## 22. Mental model
1. The browser asks for `/jobs/5`.
2. Next.js finds `app/jobs/[id]/page.tsx` and runs the **server components**, which fetch data.
3. It sends ready HTML, plus the JavaScript for the **client components**.
4. The browser makes the client parts interactive.
5. After that, clicks on `Link` move between pages without a full reload.
