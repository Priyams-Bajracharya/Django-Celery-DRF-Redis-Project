# TanStack Query (React Query) — Complete Notes

> **Goal:** Understand what TanStack Query is, why it exists, how it works, its important concepts, and how to use it in real-world React and Next.js applications.

---

# 1. What is TanStack Query?

**Definition:**

TanStack Query is a data-fetching and server-state management library for React and other frameworks.

It helps applications fetch, cache, synchronize, update, and manage data received from external sources such as backend APIs.

It was previously known as **React Query**.

### In simple words

Imagine your React application needs data from a Django backend.

Normally, you would have to manage:

- Making API requests.
- Storing the returned data.
- Tracking loading states.
- Handling errors.
- Caching previously fetched data.
- Refreshing outdated data.
- Keeping multiple components synchronized.

TanStack Query handles most of this work for you.

**Analogy: A personal data manager**

Imagine you have an assistant who:
1. Fetches information whenever you need it.
2. Keeps a copy so you don't have to request it repeatedly.
3. Checks whether the information is outdated.
4. Refreshes information when necessary.
5. Notifies everyone using that information when it changes.

That is essentially what TanStack Query does for your frontend.

---

# 2. Why Does TanStack Query Exist?

Let's understand the problem it solves.

Imagine you're building an employee management dashboard.

Your Django backend provides:

```http
GET /api/employees/
```

Your React frontend needs to display those employees.

Without TanStack Query, you might write:

```jsx
import { useEffect, useState } from 'react';

function Employees() {
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch('/api/employees/')
      .then(res => {
        if (!res.ok) {
          throw new Error('Failed to fetch employees');
        }

        return res.json();
      })
      .then(data => setEmployees(data))
      .catch(err => setError(err))
      .finally(() => setLoading(false));
  }, []);

  // Render UI...
}
```

This works perfectly for a basic example.

However, consider what happens when your application grows.

You now need:

- The same employee data in multiple components.
- Automatic refreshing when data becomes outdated.
- Refetching after creating an employee.
- Pagination and filtering.
- Retry logic when requests fail.
- Caching to avoid unnecessary requests.
- Background data synchronization.

You would have to implement and maintain much of this yourself.

This creates repetitive code and makes data management complicated.

### What TanStack Query provides

| Problem | TanStack Query solution |
|---|---|
| Repeated API requests | Caching |
| Managing loading states | Built-in query states |
| Managing errors | Built-in error states |
| Outdated data | Stale-time management |
| Refreshing data | Refetching and invalidation |
| Multiple components using the same data | Shared query cache |
| Retry failed requests | Retry configuration |
| Pagination | `useQuery` with page-based keys |
| Infinite scrolling | `useInfiniteQuery` |
| Updating server data | `useMutation` |

**Main takeaway:** TanStack Query reduces the amount of manual code required to manage server data.

---

# 3. Understanding Server State vs Client State

Before learning TanStack Query, you must understand this distinction.

## 3.1 Server State

**Definition:** Data that belongs to an external source, usually a backend or database, and is accessed through an API.

Examples:

- Employee records.
- User profiles.
- Dashboard analytics.
- Job listings.
- Orders.
- Messages retrieved from a backend.

Characteristics:

- Usually fetched asynchronously.
- Can change outside your frontend.
- May become outdated.
- Needs synchronization with the server.
- Can be shared between multiple components.

**Analogy:** A bank account balance.

Your frontend can display the balance, but the actual balance belongs to the bank's server.

Your frontend only has a copy of that information.

## 3.2 Client State

**Definition:** Data that belongs to the frontend application and is managed locally.

Examples:

- Whether a sidebar is open.
- Selected theme.
- Current modal visibility.
- Temporary form values.
- Selected tabs.
- UI preferences.

**Analogy:** The position of a chair in your room.

It belongs to your local environment and doesn't need to be fetched from a remote server.

## 3.3 TanStack Query vs useState vs Jotai

| Tool | Main responsibility |
|---|---|
| `useState` | Local component state |
| Jotai | Shared client-side state |
| TanStack Query | Server-side data management |

Example:

Imagine an employee dashboard.

- Employee records from Django → TanStack Query.
- Currently selected employee filter → Jotai or useState.
- Whether a dropdown is open → useState.

**Important:** TanStack Query does not replace `useState` or Jotai. They solve different problems.

---

# 4. How TanStack Query Works

Understand this flow before moving to the code.

```text
              REACT COMPONENT
                     |
                     |
              Needs employee data
                     |
                     v
               TANSTACK QUERY
                     |
                     |
              Checks its cache
                     |
             +-------+-------+
             |               |
          Fresh data      No data or
          available       stale data
             |               |
             v               v
          Return          Fetch API
          cached data        |
                             v
                       DJANGO BACKEND
                             |
                             v
                         DATABASE
                             |
                             v
                       API Response
                             |
                             v
                     Update query cache
                             |
                             v
                      Update React UI
```

### Important points

1. React requests data through TanStack Query.
2. TanStack Query checks whether usable cached data exists.
3. If appropriate, it fetches data from the backend.
4. The response is stored in its cache.
5. React receives the data and renders the UI.

TanStack Query can also return existing cached data immediately while refreshing it in the background.

---

# 5. Installation

For a React or Next.js project:

```bash
pnpm add @tanstack/react-query
```

Optional: Install developer tools.

```bash
pnpm add @tanstack/react-query-devtools
```

---

# 6. Setting Up TanStack Query

Before using query hooks, you must configure TanStack Query in your application.

There are two important concepts:

### QueryClient

**Definition:** The central object responsible for managing the query cache and coordinating queries and mutations.

Think of it as the manager of your application's server data.

### QueryClientProvider

**Definition:** A React provider that makes a QueryClient available to components throughout its component tree.

Think of it as giving every employee access to the company's central information system.

## Basic setup

```jsx
import {
  QueryClient,
  QueryClientProvider
} from '@tanstack/react-query';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <YourApplication />
    </QueryClientProvider>
  );
}

export default App;
```

Now components inside the provider can use TanStack Query hooks.

## Next.js setup

In Next.js App Router, providers should be created in a Client Component.

**providers.jsx**

```jsx
'use client';

import {
  QueryClient,
  QueryClientProvider
} from '@tanstack/react-query';

import { useState } from 'react';

export default function Providers({ children }) {
  const [queryClient] = useState(
    () => new QueryClient()
  );

  return (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  );
}
```

**app/layout.jsx**

```jsx
import Providers from './providers';

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          {children}
        </Providers>
      </body>
    </html>
  );
}
```

Why use `useState` to create the QueryClient?

It ensures that the client instance remains stable across renders of the provider.

**Important Next.js note:** Avoid sharing one module-level QueryClient across server requests. For server-side fetching, create a separate QueryClient for each request. Client-side providers can maintain their own stable instance.

---

# 7. The Most Important Concept: useQuery()

`useQuery()` is used to retrieve data from a server.

**Definition:** A React hook that fetches and manages asynchronous server data, including caching, loading states, errors, and refetching.

Think of it as asking your backend:

"Give me the information I need."

## Basic syntax

```jsx
import { useQuery } from '@tanstack/react-query';

const result = useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
});
```

There are two essential properties.

### 7.1 queryKey

**Definition:** A unique identifier used by TanStack Query to identify and organize cached data.

Example:

```jsx
queryKey: ['employees']
```

Think of a query key as a label on a storage box.

If the box is labelled Employees, TanStack Query knows where to find the cached employee data.

Other examples:

```jsx
['employees']
['users']
['orders']
['analytics']
['employees', 10]
['employees', { department: 'IT' }]
```

Different keys identify different datasets.

### 7.2 queryFn

**Definition:** An asynchronous function that fetches data and returns a Promise containing the result.

Example:

```jsx
const fetchEmployees = async () => {
  const response = await fetch('/api/employees/');

  if (!response.ok) {
    throw new Error('Failed to fetch employees');
  }

  return response.json();
};
```

Then:

```jsx
const { data } = useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
});
```

The returned data becomes available through `data`.

**Important:** Your query function must return the fetched data or throw an error. A successful HTTP response does not automatically mean your API call succeeded from the application's perspective.

Also, `fetch()` does not automatically throw for HTTP errors such as 404 or 500. You must check `response.ok`.

## Complete example

```jsx
import { useQuery } from '@tanstack/react-query';

async function fetchEmployees() {
  const response = await fetch('/api/employees/');

  if (!response.ok) {
    throw new Error('Unable to fetch employees');
  }

  return response.json();
}

function Employees() {
  const {
    data,
    isPending,
    isError,
    error
  } = useQuery({
    queryKey: ['employees'],
    queryFn: fetchEmployees,
  });

  if (isPending) return <p>Loading...</p>;

  if (isError) return <p>{error.message}</p>;

  return (
    <div>
      {data.map(employee => (
        <p key={employee.id}>
          {employee.name}
        </p>
      ))}
    </div>
  );
}
```

---

# 8. Understanding useQuery Return Values

`useQuery()` returns an object containing useful information about the query.

| Property | Meaning |
|---|---|
| `data` | The fetched data |
| `error` | Error information |
| `isPending` | No successful data is available yet |
| `isLoading` | Initial fetch is in progress |
| `isFetching` | A fetch is currently happening |
| `isError` | Query encountered an error |
| `isSuccess` | Query has successfully fetched data |
| `refetch` | Manually trigger another fetch |
| `status` | Overall query status |
| `fetchStatus` | Current fetching activity |

### Important distinction: isPending vs isFetching

Imagine you open an employee page for the first time.

- `isPending`: No data has been successfully loaded yet.
- `isFetching`: A request is currently running.

Now imagine you already have cached employee data, but TanStack Query is refreshing it.

- `isPending`: False.
- `isFetching`: True.
- `data`: Existing cached data is still available.

This is why `isFetching` and `isPending` are not interchangeable.

### Query status vs Fetch status

TanStack Query tracks two different things.

**Query status:**

- `pending`
- `success`
- `error`

**Fetch status:**

- `fetching`
- `paused`
- `idle`

Think of query status as the result of your work, while fetch status tells you whether work is currently happening.

---

# 9. Query Keys in Detail

Query keys are extremely important because they determine how data is stored and retrieved from the cache.

## 9.1 Simple query keys

```jsx
['users']
['employees']
['products']
```

## 9.2 Query keys with parameters

Imagine fetching a particular employee.

```jsx
useQuery({
  queryKey: ['employees', 10],
  queryFn: () => fetchEmployee(10),
});
```

For employee 20:

```jsx
useQuery({
  queryKey: ['employees', 20],
  queryFn: () => fetchEmployee(20),
});
```

These are different queries.

Their results are cached separately.

## 9.3 Query keys with filters

```jsx
useQuery({
  queryKey: ['employees', { department: 'IT' }],
  queryFn: () => fetchEmployees('IT'),
});
```

If the department changes to HR, the query key changes.

```jsx
['employees', { department: 'HR' }]
```

TanStack Query can now manage the filtered data separately.

## 9.4 Query key rules

1. Query keys should be arrays.
2. Keys must be serializable.
3. Keys should uniquely identify the data being fetched.
4. Include variables that change the returned data.
5. Avoid using random values or timestamps as unnecessary key components.

### Query key hierarchy

A useful organization:

```jsx
const employeeKeys = {
  all: ['employees'],

  lists: () => ['employees', 'list'],

  list: (filters) => [
    'employees',
    'list',
    filters
  ],

  details: () => ['employees', 'detail'],

  detail: (id) => [
    'employees',
    'detail',
    id
  ],
};
```

Usage:

```jsx
useQuery({
  queryKey: employeeKeys.detail(10),
  queryFn: () => fetchEmployee(10),
});
```

This makes larger applications easier to maintain.

**Important:** Query keys are compared through deterministic hashing, not ordinary JavaScript object reference equality. Object property order does not affect the hash, but array item order does.

---

# 10. Caching

**Definition:** Caching means temporarily storing previously fetched data so it can be reused instead of always requesting it again.

Analogy:

Imagine you frequently look up a phone number.

Instead of searching your contact book every time, you remember it.

That saved information is similar to cached data.

## How TanStack Query caching works

1. You request employee data.
2. The backend returns the data.
3. TanStack Query stores the result in its cache.
4. Another component requests the same query key.
5. It can reuse the cached result.

This avoids unnecessary repeated fetching.

### Important: Cache does not mean data is permanently fresh.

Cached data can become outdated.

This brings us to the next concept.

---

# 11. staleTime and gcTime

These are two concepts you must understand clearly.

## 11.1 staleTime

**Definition:** The amount of time fetched data is considered fresh.

Analogy:

Imagine you checked a restaurant's opening hours.

You trust that information for the next 30 minutes.

After 30 minutes, you consider it potentially outdated and want to check again.

That is similar to staleTime.

Example:

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  staleTime: 60 * 1000,
});
```

The data is considered fresh for 60 seconds.

After 60 seconds, it becomes stale.

**Important:** Stale does not mean deleted.

It simply means TanStack Query is allowed to refetch it when an appropriate trigger occurs.

## 11.2 gcTime

**Definition:** The amount of time an inactive query remains in the cache before garbage collection.

Analogy:

Imagine keeping an unused document on your desk for five minutes.

If nobody needs it during those five minutes, you put it away.

That is similar to gcTime.

Example:

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  gcTime: 5 * 60 * 1000,
});
```

An inactive query can remain in the cache for five minutes before being removed.

## staleTime vs gcTime

| staleTime | gcTime |
|---|---|
| Controls freshness | Controls cache retention |
| Determines when data becomes stale | Determines when inactive data is removed |
| Applies to data freshness | Applies to inactive queries |
| Does not delete data | Can lead to cache garbage collection |

**Remember:**

- staleTime = How long do I trust this data?
- gcTime = How long do I keep unused cached data?

The default staleTime is `0`, meaning data is immediately stale after a successful fetch.

The default gcTime in the browser is generally five minutes.

---

# 12. Refetching

**Definition:** Refetching means requesting the data again from the server.

TanStack Query can refetch data in several ways.

### 12.1 Manual refetch

```jsx
const { data, refetch } = useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
});

<button onClick={() => refetch()}>
  Refresh
</button>
```

Useful when users click a refresh button.

### 12.2 Refetch on window focus

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  refetchOnWindowFocus: true,
});
```

When the user switches to another browser tab and returns, TanStack Query can refetch stale data.

### 12.3 Refetch on reconnect

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  refetchOnReconnect: true,
});
```

When the internet connection returns, stale queries can be refetched.

### 12.4 Refetch on mount

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  refetchOnMount: true,
});
```

When a component mounts, stale data can be refetched.

### 12.5 Automatic polling

```jsx
useQuery({
  queryKey: ['job-status', jobId],
  queryFn: () => fetchJobStatus(jobId),
  refetchInterval: 5000,
});
```

The query refetches approximately every five seconds.

Useful for:

- Background job status.
- Processing progress.
- Order tracking.
- Periodically refreshed dashboards.

You can also configure `refetchIntervalInBackground` to control whether polling continues when the browser tab is in the background.

**Important:** Refetching is generally based on staleness and configured triggers. It does not mean every query fetches on every render.

---

# 13. useMutation()

Now let's move to another essential concept.

`useQuery()` is for reading data.

`useMutation()` is for changing data on the server.

**Definition:** A React hook used to execute operations that create, update, or delete server-side data.

Analogy:

- useQuery = Asking a library to show you a book.
- useMutation = Adding, editing, or removing a book from that library.

Common operations:

| HTTP method | Typical purpose | TanStack Query |
|---|---|---|
| GET | Retrieve data | useQuery |
| POST | Create data | useMutation |
| PUT | Replace data | useMutation |
| PATCH | Update data | useMutation |
| DELETE | Delete data | useMutation |

## Example: Creating an employee

First, create an API function.

```jsx
async function createEmployee(employee) {
  const response = await fetch('/api/employees/', {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
    },

    body: JSON.stringify(employee),
  });

  if (!response.ok) {
    throw new Error('Failed to create employee');
  }

  return response.json();
}
```

Now use the mutation hook.

```jsx
import { useMutation } from '@tanstack/react-query';

function AddEmployee() {
  const mutation = useMutation({
    mutationFn: createEmployee,
  });

  function handleSubmit() {
    mutation.mutate({
      name: 'John',
      department: 'IT',
    });
  }

  return (
    <button
      onClick={handleSubmit}
      disabled={mutation.isPending}
    >
      {mutation.isPending
        ? 'Creating...'
        : 'Create Employee'}
    </button>
  );
}
```

### Important mutation properties

| Property | Meaning |
|---|---|
| `mutate()` | Executes the mutation |
| `mutateAsync()` | Executes mutation and returns a Promise |
| `isPending` | Mutation is running |
| `isSuccess` | Mutation succeeded |
| `isError` | Mutation failed |
| `error` | Error information |
| `data` | Mutation response |
| `reset()` | Resets mutation state |

### mutate vs mutateAsync

**mutate():**

```jsx
mutation.mutate(employee);
```

Starts the mutation without returning a Promise to await.

**mutateAsync():**

```jsx
try {
  const result = await mutation.mutateAsync(employee);

  console.log(result);
} catch (error) {
  console.log(error);
}
```

Returns a Promise, allowing you to use normal async/await logic.

---

# 14. Mutation Lifecycle Callbacks

Mutations support callbacks that execute at different stages.

### onMutate

Runs before the mutation function executes.

Often used for optimistic updates.

### onSuccess

Runs when the mutation succeeds.

### onError

Runs when the mutation fails.

### onSettled

Runs after the mutation finishes, whether it succeeded or failed.

Example:

```jsx
const mutation = useMutation({
  mutationFn: createEmployee,

  onMutate: () => {
    console.log('Starting mutation');
  },

  onSuccess: (data) => {
    console.log('Employee created', data);
  },

  onError: (error) => {
    console.log('Something went wrong', error);
  },

  onSettled: () => {
    console.log('Mutation finished');
  },
});
```

These callbacks are useful for notifications, cache updates, cleanup, and other side effects.

**Important:** In TanStack Query v5, the query-level `onSuccess`, `onError`, and `onSettled` callbacks were removed from `useQuery`. Mutation callbacks still exist.

---

# 15. Query Invalidation

This is one of the most important practical concepts.

**Definition:** Query invalidation marks cached data as stale so it can be refreshed when appropriate.

Imagine:

1. You fetch all employees.
2. You create a new employee.
3. The backend now contains the new employee.
4. But the cached employee list might still contain the old data.

How do you refresh it?

You invalidate the query.

## Example

```jsx
import {
  useMutation,
  useQueryClient
} from '@tanstack/react-query';

function AddEmployee() {
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: createEmployee,

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['employees'],
      });
    },
  });

  // Rest of component...
}
```

What happens?

1. Employee creation succeeds.
2. TanStack Query invalidates the employee list.
3. The cached data is marked stale.
4. Active matching queries are normally refetched.
5. The frontend receives updated data.

### Why is useQueryClient needed?

`useQueryClient()` gives your component access to the central QueryClient instance.

This allows you to interact with the query cache.

### Partial query-key matching

Imagine you have:

```jsx
['employees']
['employees', 'list']
['employees', 'detail', 10]
```

Invalidating:

```jsx
queryClient.invalidateQueries({
  queryKey: ['employees'],
});
```

By default, this matches the parent key and its descendants.

You can use exact matching:

```jsx
queryClient.invalidateQueries({
  queryKey: ['employees'],
  exact: true,
});
```

This targets only the exact key.

---

# 16. Updating the Cache Directly

Sometimes you already know the updated data.

Instead of making another API request, you can update the cache yourself.

This is done using `setQueryData()`.

Example:

```jsx
queryClient.setQueryData(
  ['employee', 10],
  updatedEmployee
);
```

This immediately updates the cached data for that query.

### Invalidation vs setQueryData

| invalidateQueries | setQueryData |
|---|---|
| Marks data stale | Directly changes cached data |
| Can trigger refetching | Does not require a refetch |
| Useful when you want fresh server data | Useful when you already know the correct updated data |

You can also combine both approaches.

For example, update a detail cache immediately and invalidate the employee list.

---

# 17. Optimistic Updates

**Definition:** An optimistic update means updating the UI before the backend confirms that the operation succeeded.

Analogy:

Imagine sending a message in a chat application.

The message appears immediately instead of waiting for the server to confirm it.

If sending fails, the UI can revert the message.

That is an optimistic update.

## Why use it?

It makes applications feel faster and more responsive.

## Example: Updating employee information

```jsx
const mutation = useMutation({
  mutationFn: updateEmployee,

  onMutate: async (updatedEmployee) => {
    await queryClient.cancelQueries({
      queryKey: ['employees'],
    });

    const previousEmployees =
      queryClient.getQueryData(['employees']);

    queryClient.setQueryData(
      ['employees'],
      old => old?.map(employee =>
        employee.id === updatedEmployee.id
          ? { ...employee, ...updatedEmployee }
          : employee
      )
    );

    return { previousEmployees };
  },

  onError: (error, variables, context) => {
    queryClient.setQueryData(
      ['employees'],
      context.previousEmployees
    );
  },

  onSettled: () => {
    queryClient.invalidateQueries({
      queryKey: ['employees'],
    });
  },
});
```

### Understand the flow

```text
User updates employee
          |
          v
Update UI immediately
          |
          v
Send request to backend
          |
     +----+----+
     |         |
  Success    Failure
     |         |
     v         v
 Keep update  Restore old data
     |         |
     +----+----+
          |
          v
     Synchronize data
```

Important concepts:

- `cancelQueries()` prevents an ongoing query from overwriting your optimistic change.
- `getQueryData()` retrieves existing cached data.
- `setQueryData()` updates cached data.
- Returning context from `onMutate` allows you to use it for rollback.
- `onSettled` can invalidate the query to synchronize with the server.

Optimistic updates are useful, but not every mutation needs them. For many applications, invalidating and refetching is simpler and safer.

---

# 18. Dependent Queries

**Definition:** A dependent query is a query that runs only after another query has provided the information it needs.

Example:

You first fetch a user.

Then you fetch that user's orders.

```jsx
const { data: user } = useQuery({
  queryKey: ['user'],
  queryFn: fetchUser,
});

const { data: orders } = useQuery({
  queryKey: ['orders', user?.id],
  queryFn: () => fetchOrders(user.id),
  enabled: !!user?.id,
});
```

### What does enabled do?

`enabled` controls whether a query is allowed to execute automatically.

Here:

```jsx
enabled: !!user?.id
```

The query only runs when a user ID exists.

Analogy:

You cannot look up someone's order history before knowing who the person is.

**Important:** Dependent queries can introduce sequential network requests. If possible, consider whether your backend can provide the required information in one request.

---

# 19. Parallel Queries

**Definition:** Parallel queries are multiple independent queries that execute at the same time.

Example:

A dashboard needs employees, departments, and analytics.

```jsx
const employees = useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
});

const departments = useQuery({
  queryKey: ['departments'],
  queryFn: fetchDepartments,
});

const analytics = useQuery({
  queryKey: ['analytics'],
  queryFn: fetchAnalytics,
});
```

These independent queries can run in parallel.

For a dynamic number of queries, TanStack Query also provides `useQueries()`.

---

# 20. Pagination

**Definition:** Pagination divides a large dataset into smaller pages.

Instead of fetching 10,000 employees at once, you fetch 20 at a time.

Example:

```jsx
const [page, setPage] = useState(1);

const { data, isPending } = useQuery({
  queryKey: ['employees', page],

  queryFn: () => fetchEmployees(page),

  placeholderData: keepPreviousData,
});
```

### Why include page in queryKey?

Because each page represents different data.

```jsx
['employees', 1]
['employees', 2]
['employees', 3]
```

Each page can have its own cache entry.

### What is keepPreviousData?

In v5, `keepPreviousData` is an exported helper used as `placeholderData`.

It allows the previous successful data to remain visible while the next page loads.

Example:

```jsx
import {
  useQuery,
  keepPreviousData
} from '@tanstack/react-query';
```

This prevents the UI from becoming empty every time the page changes.

---

# 21. Infinite Queries

**Definition:** An infinite query is used to fetch data in multiple batches as the user continues scrolling or requests more results.

Common examples:

- Social media feeds.
- Chat history.
- Product listings.
- Activity feeds.

TanStack Query provides `useInfiniteQuery()`.

Example:

```jsx
const {
  data,
  fetchNextPage,
  hasNextPage,
  isFetchingNextPage
} = useInfiniteQuery({
  queryKey: ['employees'],

  queryFn: ({ pageParam }) =>
    fetchEmployees(pageParam),

  initialPageParam: 1,

  getNextPageParam: (lastPage) =>
    lastPage.nextPage ?? undefined,
});
```

To fetch the next page:

```jsx
<button
  onClick={() => fetchNextPage()}
  disabled={!hasNextPage || isFetchingNextPage}
>
  Load More
</button>
```

### Important properties

| Property | Meaning |
|---|---|
| `fetchNextPage()` | Fetches the next page |
| `hasNextPage` | Whether another page exists |
| `isFetchingNextPage` | Whether the next page is loading |
| `data.pages` | Contains fetched pages |
| `data.pageParams` | Contains the parameters used for pages |

### Pagination vs Infinite Queries

| Pagination | Infinite query |
|---|---|
| Usually displays one page at a time | Accumulates multiple pages |
| Page numbers or previous/next buttons | Load more or scrolling |
| Often uses useQuery | Uses useInfiniteQuery |

---

# 22. Error Handling and Retry

TanStack Query can automatically retry failed queries.

Example:

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  retry: 3,
});
```

This means it can retry a failed query up to three times.

You can disable retries:

```jsx
retry: false
```

You can also configure a delay:

```jsx
retryDelay: 1000
```

This sets the retry delay to one second.

For more control:

```jsx
retry: (failureCount, error) => {
  if (error.status === 404) {
    return false;
  }

  return failureCount < 3;
}
```

In production, avoid retrying errors that will not improve with another attempt, such as invalid requests.

### Important

Retry behavior is configurable and differs between queries and mutations.

By default, browser queries retry failed requests three times, while mutations do not automatically retry.

---

# 23. Query Cancellation

Sometimes a request is no longer needed.

Example:

A user searches for:

```text
John
```

Before the request finishes, the user changes the search to:

```text
John Smith
```

The first request might no longer be useful.

TanStack Query supports cancellation using AbortSignal.

Example:

```jsx
useQuery({
  queryKey: ['employees', search],

  queryFn: async ({ signal }) => {
    const response = await fetch(
      `/api/employees/?search=${search}`,
      { signal }
    );

    if (!response.ok) {
      throw new Error('Search failed');
    }

    return response.json();
  },
});
```

TanStack Query provides the signal to the query function.

The fetch API uses it to cancel the request when the query is cancelled.

**Why useful?**

- Avoid unnecessary network work.
- Prevent outdated requests from continuing.
- Improve search experiences.

---

# 24. select Option

`select` allows you to transform the data returned by a query for a particular component.

Example:

Your backend returns:

```json
[
  { "id": 1, "name": "John", "department": "IT" },
  { "id": 2, "name": "Sarah", "department": "HR" }
]
```

But your component only needs employee names.

```jsx
const { data: employeeNames } = useQuery({
  queryKey: ['employees'],

  queryFn: fetchEmployees,

  select: employees =>
    employees.map(employee => employee.name),
});
```

Now `employeeNames` contains:

```jsx
['John', 'Sarah']
```

**Important:** `select` transforms the data exposed by that observer. It does not replace the original data stored in the query cache.

---

# 25. initialData vs placeholderData

Both can provide data before a new query fetch completes, but they behave differently.

### initialData

Provides initial data that becomes part of the query cache.

Example:

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  initialData: [],
});
```

This can be useful when you already have valid initial data.

### placeholderData

Provides temporary data to the observer while the query is fetching.

Example:

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: fetchEmployees,
  placeholderData: [],
});
```

### Difference

| initialData | placeholderData |
|---|---|
| Used as initial cached data | Temporary observer-level data |
| Treated as successful query data | Does not represent a completed fetch |
| Can persist in cache | Does not become the query's cached result |

Do not use placeholder data as a substitute for actual server data when correctness matters.

---

# 26. QueryClient Important Methods

You will frequently use `useQueryClient()` to access the QueryClient.

Important methods:

| Method | Purpose |
|---|---|
| `invalidateQueries()` | Marks matching queries stale |
| `refetchQueries()` | Explicitly refetches matching queries |
| `getQueryData()` | Reads cached data |
| `setQueryData()` | Updates cached data |
| `getQueriesData()` | Reads data from multiple matching queries |
| `setQueriesData()` | Updates multiple matching cache entries |
| `removeQueries()` | Removes matching queries from the cache |
| `cancelQueries()` | Cancels matching queries |
| `clear()` | Clears the entire query and mutation cache |

Example:

```jsx
const queryClient = useQueryClient();

// Read cached data
const employees = queryClient.getQueryData([
  'employees'
]);

// Update cached data
queryClient.setQueryData(
  ['employees'],
  updatedEmployees
);

// Invalidate data
queryClient.invalidateQueries({
  queryKey: ['employees']
});
```

Be careful with methods such as `clear()` and `removeQueries()` because they can remove useful cached information.

---

# 27. TanStack Query Devtools

**Definition:** A developer tool that allows you to inspect queries, their status, cached data, and other query information.

Install:

```bash
pnpm add @tanstack/react-query-devtools
```

Add it inside your provider:

```jsx
import {
  ReactQueryDevtools
} from '@tanstack/react-query-devtools';

<QueryClientProvider client={queryClient}>
  {children}

  <ReactQueryDevtools initialIsOpen={false} />
</QueryClientProvider>
```

Devtools help you inspect:

- Active queries.
- Inactive queries.
- Query keys.
- Cached data.
- Stale queries.
- Fetching queries.
- Query errors.

Very useful when debugging why an API request is or isn't happening.

---

# 28. Important Query Options Cheat Sheet

These are some of the most useful options you should recognize.

| Option | Purpose |
|---|---|
| `queryKey` | Identifies cached data |
| `queryFn` | Fetching function |
| `enabled` | Controls automatic execution |
| `staleTime` | Freshness duration |
| `gcTime` | Inactive cache retention |
| `retry` | Controls query retries |
| `retryDelay` | Retry delay |
| `refetchInterval` | Automatic periodic fetching |
| `refetchOnMount` | Refetch behavior on mount |
| `refetchOnWindowFocus` | Refetch behavior on focus |
| `refetchOnReconnect` | Refetch behavior on reconnect |
| `select` | Transforms returned data |
| `initialData` | Provides initial cached data |
| `placeholderData` | Provides temporary observer data |
| `meta` | Attaches additional metadata to a query |

You do not need to memorize every option immediately. You should know what each one does and when it might be useful.

---

# 29. How TanStack Query Fits Into a Real Application

Let's imagine a real employee management application built using:

- Next.js
- React
- TanStack Query
- Django REST Framework
- PostgreSQL

Here is the architecture:

```text
              USER
               |
               v
          NEXT.JS FRONTEND
               |
               v
          REACT COMPONENT
               |
               v
         TANSTACK QUERY
               |
        +------+------+
        |             |
     useQuery      useMutation
        |             |
        v             v
      GET API      POST/PATCH/DELETE
        |             |
        +------+------+
               |
               v
          DJANGO API
               |
               v
          BUSINESS LOGIC
               |
               v
           POSTGRESQL
```

### Example: Employee dashboard

| User action | What happens |
|---|---|
| Opens dashboard | useQuery fetches employees |
| Opens employee profile | useQuery fetches employee details |
| Changes department filter | Query key changes and filtered data is fetched |
| Creates employee | useMutation sends POST request |
| Updates employee | useMutation sends PATCH request |
| Deletes employee | useMutation sends DELETE request |
| Mutation succeeds | Relevant cached queries are invalidated or updated |
| Returns to dashboard | Cached data may appear immediately, with refetching if needed |

This is how TanStack Query helps manage the frontend's relationship with the backend.

---

# 30. TanStack Query and Next.js

There is one additional concept worth understanding when using TanStack Query with Next.js.

Next.js has Server Components and Client Components.

TanStack Query hooks such as `useQuery` and `useMutation` are React hooks used in Client Components.

Example:

```jsx
'use client';

import { useQuery } from '@tanstack/react-query';

export default function Employees() {
  const query = useQuery({
    queryKey: ['employees'],
    queryFn: fetchEmployees,
  });

  // Render UI
}
```

### What about Server Components?

Next.js can fetch data directly inside Server Components.

TanStack Query also supports server-side prefetching and hydration.

**Definition: Hydration**

Hydration is the process of transferring server-fetched query data into the browser's TanStack Query cache so the client can reuse it.

Important tools:

- `QueryClient`
- `prefetchQuery()`
- `dehydrate()`
- `HydrationBoundary`

A simplified example:

```jsx
import {
  QueryClient,
  dehydrate,
  HydrationBoundary
} from '@tanstack/react-query';

export default async function Page() {
  const queryClient = new QueryClient();

  await queryClient.prefetchQuery({
    queryKey: ['employees'],
    queryFn: fetchEmployees,
  });

  return (
    <HydrationBoundary state={dehydrate(queryClient)}>
      <Employees />
    </HydrationBoundary>
  );
}
```

The client component can then use the same query key and access the prefetched data.

**Important:** This is an advanced integration. You should learn basic client-side queries before worrying about hydration.

Also, the server-side `fetchEmployees` function must be suitable for the server environment. A relative browser URL may need to be replaced with an absolute backend URL.

---

# 31. Common Mistakes to Avoid

### 1. Using useQuery for POST requests

Wrong approach:

```jsx
useQuery({
  queryKey: ['create-employee'],
  queryFn: createEmployee,
});
```

Better:

```jsx
useMutation({
  mutationFn: createEmployee,
});
```

### 2. Forgetting query keys

Wrong:

```jsx
useQuery({
  queryFn: () => fetchEmployee(id),
});
```

Correct:

```jsx
useQuery({
  queryKey: ['employee', id],
  queryFn: () => fetchEmployee(id),
});
```

### 3. Not including changing variables in query keys

If the page or filter changes the returned data, it should generally be reflected in the query key.

### 4. Forgetting to check fetch response status

Remember that fetch does not automatically throw for HTTP 400 or 500 responses.

### 5. Thinking stale data is deleted

Stale data can still be displayed. Stale means it is eligible for refetching.

### 6. Confusing staleTime with gcTime

- staleTime controls freshness.
- gcTime controls inactive cache retention.

### 7. Forgetting to update or invalidate queries after mutations

A successful backend update does not automatically mean every cached frontend query has been updated.

### 8. Creating a new QueryClient on every render

The QueryClient instance should remain stable in the provider.

### 9. Using TanStack Query for everything

It is not a replacement for local state management.

### 10. Assuming every component fetches independently

Components using the same QueryClient and matching query keys can share the same cached query and its ongoing request.

---

# 32. Quick Comparison: TanStack Query vs Other Tools

| Tool | Main purpose |
|---|---|
| Fetch API | Makes HTTP requests |
| Axios | HTTP client |
| useState | Local React state |
| useEffect | Synchronizing with external systems |
| Jotai | Shared client state |
| TanStack Query | Server-state management |
| Redux | Centralized application state management |

### Is TanStack Query a replacement for Axios?

No.

TanStack Query manages server data. Axios makes HTTP requests.

You can use Axios inside a TanStack Query `queryFn`.

Example:

```jsx
useQuery({
  queryKey: ['employees'],
  queryFn: () => axios.get('/api/employees/')
    .then(response => response.data),
});
```

They work together.

---

# 33. Important Terminology

| Term | Simple definition |
|---|---|
| Server State | Data owned by a backend |
| Client State | Data owned by the frontend |
| Query | A request to retrieve data |
| Mutation | An operation that changes server data |
| Query Key | Unique identity of cached query data |
| Query Function | Function that fetches data |
| Cache | Temporary storage of fetched data |
| Stale | Data considered potentially outdated |
| Fresh | Data within its freshness period |
| Invalidation | Marking cached data as stale |
| Refetching | Requesting data again |
| Garbage Collection | Removing inactive cached data |
| Optimistic Update | Updating the UI before server confirmation |
| Dependent Query | Query that waits for another query |
| Parallel Query | Multiple independent queries running together |
| Pagination | Dividing results into pages |
| Infinite Query | Fetching multiple pages incrementally |
| Hydration | Transferring prefetched query data to the client |

---

# 34. The Essential Cheat Sheet

If you forget everything else, remember this:

| What you want to do | What you use |
|---|---|
| Fetch data | `useQuery()` |
| Identify cached data | `queryKey` |
| Define API request | `queryFn` |
| Create/update/delete data | `useMutation()` |
| Execute mutation | `mutate()` |
| Await mutation result | `mutateAsync()` |
| Access QueryClient | `useQueryClient()` |
| Refresh outdated queries | `invalidateQueries()` |
| Read cached data | `getQueryData()` |
| Update cached data | `setQueryData()` |
| Cancel queries | `cancelQueries()` |
| Control freshness | `staleTime` |
| Control inactive cache retention | `gcTime` |
| Control automatic execution | `enabled` |
| Periodically fetch data | `refetchInterval` |
| Load more pages | `useInfiniteQuery()` |
| Inspect query cache | React Query Devtools |
| Transfer prefetched data | Hydration |

---

# 35. How to Know You Actually Understand TanStack Query

Reading documentation is not the same as being able to use a library.

Try building a small employee management application.

## Practical project

Build an application with the following features:

### Part 1 — Fetching

- Fetch all employees from an API.
- Display them in a table.
- Show a loading state.
- Show an error state.

**Concepts:** `useQuery`, `queryKey`, `queryFn`.

### Part 2 — Details

- Click an employee.
- Fetch their individual details.
- Display their profile.

**Concepts:** Dynamic query keys, dependent data.

### Part 3 — Creating

- Create a new employee.
- Send the information to the backend.
- Show success or error feedback.

**Concepts:** `useMutation`, `mutate`, mutation states.

### Part 4 — Updating and deleting

- Edit employee details.
- Delete an employee.
- Refresh the employee list after successful operations.

**Concepts:** Mutation callbacks, invalidation.

### Part 5 — Filtering and pagination

- Filter employees by department.
- Add pagination.
- Keep previous page data visible during fetching.

**Concepts:** Query keys, `placeholderData`, `keepPreviousData`.

### Part 6 — Advanced features

- Implement automatic status polling.
- Try an optimistic update.
- Inspect the cache using Devtools.

**Concepts:** `refetchInterval`, optimistic updates, QueryClient.

---

# 36. Final Mental Model

Think about TanStack Query this way:

Your backend owns the actual data.

Your frontend requests a copy of that data.

TanStack Query manages that copy.

It remembers the data, checks whether it is fresh, fetches updates when appropriate, and helps synchronize your UI with the backend.

Remember these five foundations:

1. **useQuery:** Get data.
2. **useMutation:** Change data.
3. **Query Keys:** Identify data.
4. **Caching:** Reuse previously fetched data.
5. **Invalidation:** Mark outdated data so it can be refreshed.

Once these five concepts make sense, the rest of TanStack Query becomes much easier to understand.

---

## Official Documentation

- [TanStack Query — Overview](https://tanstack.com/query/latest/docs/framework/react/overview)
- [Queries](https://tanstack.com/query/latest/docs/framework/react/guides/queries)
- [Query Keys](https://tanstack.com/query/latest/docs/framework/react/guides/query-keys)
- [Mutations](https://tanstack.com/query/latest/docs/framework/react/guides/mutations)
- [Query Invalidation](https://tanstack.com/query/latest/docs/framework/react/guides/query-invalidation)
- [Important Defaults](https://tanstack.com/query/latest/docs/framework/react/guides/important-defaults)
- [Optimistic Updates](https://tanstack.com/query/latest/docs/framework/react/guides/optimistic-updates)
- [SSR and Hydration](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)

**Note:** These notes follow TanStack Query v5 conventions. Always check the official documentation when working with a particular version.