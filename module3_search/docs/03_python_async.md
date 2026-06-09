# Asynchronous Programming in Python with asyncio

## Why Async?

Python's default execution model is synchronous and single-threaded. The GIL (Global Interpreter Lock) prevents true parallelism for CPU-bound work, but I/O-bound tasks (network requests, file I/O, database queries) spend most of their time waiting. `asyncio` enables *concurrency* for I/O-bound work within a single thread using cooperative multitasking.

**Key distinction:**
- **Concurrency**: Multiple tasks make progress (asyncio, threading)
- **Parallelism**: Multiple tasks execute simultaneously (multiprocessing)

## Core Concepts

### Event Loop

The event loop is the heart of asyncio. It runs coroutines, handles I/O events, and schedules callbacks.

```python
import asyncio

async def main() -> None:
    print("Hello from async!")
    await asyncio.sleep(1)
    print("Done after 1 second")

asyncio.run(main())  # Creates, runs, and closes the event loop
```

### Coroutines

A coroutine is a function defined with `async def`. It returns a coroutine object when called — it does NOT execute until awaited.

```python
async def fetch_data(url: str) -> str:
    # Simulated I/O
    await asyncio.sleep(0.1)
    return f"Data from {url}"

# Correct: await the coroutine
result = await fetch_data("https://api.example.com")

# Wrong: this just creates the coroutine object, doesn't run it
result = fetch_data("https://api.example.com")  # RuntimeWarning
```

### Tasks and Concurrency

Use `asyncio.create_task()` or `asyncio.gather()` to run coroutines concurrently:

```python
import asyncio
import httpx

async def fetch_url(client: httpx.AsyncClient, url: str) -> dict:
    response = await client.get(url)
    return {"url": url, "status": response.status_code}

async def fetch_all(urls: list[str]) -> list[dict]:
    async with httpx.AsyncClient() as client:
        tasks = [fetch_url(client, url) for url in urls]
        results = await asyncio.gather(*tasks)  # All requests run concurrently
    return list(results)
```

`asyncio.gather()` runs all coroutines concurrently and waits for all to complete. If one raises, it propagates unless `return_exceptions=True`.

## Context Managers and Iterators

### Async Context Managers

```python
class AsyncDatabaseConnection:
    async def __aenter__(self) -> "AsyncDatabaseConnection":
        await self._connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self._disconnect()

async def main() -> None:
    async with AsyncDatabaseConnection() as db:
        await db.execute("SELECT 1")
```

### Async Generators and Iterators

```python
async def paginate_api(base_url: str) -> AsyncGenerator[list[dict], None]:
    """Yield pages from a paginated API."""
    page = 1
    async with httpx.AsyncClient() as client:
        while True:
            response = await client.get(f"{base_url}?page={page}")
            data = response.json()
            if not data:
                break
            yield data
            page += 1

async def main() -> None:
    async for page in paginate_api("https://api.example.com/items"):
        process_page(page)
```

## Synchronization Primitives

### asyncio.Lock

```python
counter = 0
lock = asyncio.Lock()

async def increment() -> None:
    global counter
    async with lock:
        current = counter
        await asyncio.sleep(0)  # yield to event loop
        counter = current + 1
```

### asyncio.Queue

A `Queue` enables producer-consumer patterns:

```python
async def producer(queue: asyncio.Queue) -> None:
    for i in range(10):
        await queue.put(i)
        await asyncio.sleep(0.1)
    await queue.put(None)  # sentinel

async def consumer(queue: asyncio.Queue) -> None:
    while True:
        item = await queue.get()
        if item is None:
            break
        print(f"Processing: {item}")
        queue.task_done()
```

## Running Blocking Code in Async Context

Use `asyncio.to_thread()` (Python 3.9+) to run blocking functions without blocking the event loop:

```python
import asyncio
import time

def blocking_io(seconds: int) -> str:
    time.sleep(seconds)  # This would block the event loop
    return f"Done after {seconds}s"

async def main() -> None:
    # Runs in a thread pool executor, doesn't block the event loop
    result = await asyncio.to_thread(blocking_io, 2)
    print(result)
```

## Best Practices

- Never call blocking I/O functions directly in async code — use `await asyncio.to_thread()`.
- Prefer `async with` over manual `__aenter__`/`__aexit__` calls.
- Use `asyncio.TaskGroup` (Python 3.11+) instead of `gather()` for better error handling.
- Set `asyncio.timeout()` to prevent hanging coroutines.
- Use `uvloop` as a drop-in replacement for the event loop in production (2-4x faster).
