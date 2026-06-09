# Python Decorators: From Basics to Advanced Patterns

## What is a Decorator?

A decorator is a callable that takes a function (or class) as input and returns a modified version of it. Decorators leverage Python's first-class functions to cleanly separate cross-cutting concerns (logging, caching, authentication) from business logic.

```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"Done {func.__name__}")
        return result
    return wrapper

@my_decorator
def greet(name: str) -> str:
    return f"Hello, {name}!"

# Equivalent to: greet = my_decorator(greet)
```

## Preserving Function Metadata with functools.wraps

Without `@wraps`, the decorated function loses its `__name__`, `__doc__`, and other attributes:

```python
import functools
from typing import Callable, TypeVar, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")

def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)  # Copies __name__, __doc__, __annotations__
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"→ {func.__name__}({args}, {kwargs})")
        result = func(*args, **kwargs)
        print(f"← {func.__name__} returned {result!r}")
        return result
    return wrapper
```

## Decorator with Arguments (Decorator Factory)

To pass arguments to a decorator, add an outer layer:

```python
import functools
import time

def retry(max_attempts: int = 3, delay: float = 1.0):
    """Retry a function on failure up to max_attempts times."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    print(f"Attempt {attempt} failed: {exc}")
                    if attempt < max_attempts:
                        time.sleep(delay)
            raise last_exception
        return wrapper
    return decorator

@retry(max_attempts=3, delay=0.5)
def unstable_api_call() -> dict:
    import random
    if random.random() < 0.7:
        raise ConnectionError("Network error")
    return {"status": "ok"}
```

## Caching with lru_cache and cache

Python's `functools.lru_cache` memoizes function results:

```python
import functools

@functools.lru_cache(maxsize=128)
def fibonacci(n: int) -> int:
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

# Python 3.9+ shorthand (unlimited cache):
@functools.cache
def factorial(n: int) -> int:
    return n * factorial(n - 1) if n else 1
```

Use `function.cache_info()` to inspect hits and misses. Call `function.cache_clear()` to invalidate.

## Class-Based Decorators

Classes can act as decorators by implementing `__call__`:

```python
import functools
import time
from typing import Callable

class Timer:
    """Decorator class that measures and records execution time."""

    def __init__(self, func: Callable) -> None:
        functools.update_wrapper(self, func)
        self.func = func
        self.total_calls = 0
        self.total_time = 0.0

    def __call__(self, *args, **kwargs):
        start = time.perf_counter()
        result = self.func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        self.total_calls += 1
        self.total_time += elapsed
        print(f"{self.func.__name__}: {elapsed:.4f}s (avg: {self.total_time/self.total_calls:.4f}s)")
        return result

@Timer
def heavy_computation(n: int) -> int:
    return sum(i ** 2 for i in range(n))
```

## Property Decorators

`@property` turns a method into a managed attribute descriptor:

```python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self._celsius = celsius

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError(f"Temperature below absolute zero: {value}")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:
        """Computed property — no setter needed."""
        return self._celsius * 9/5 + 32
```

## Stacking Decorators

Multiple decorators are applied bottom-up:

```python
@log_calls          # applied third (outermost)
@retry(attempts=2)  # applied second
@Timer              # applied first (innermost)
def api_call() -> dict:
    ...

# Equivalent to:
# api_call = log_calls(retry(attempts=2)(Timer(api_call)))
```

## Real-World Patterns

- **`@dataclass`**: Generates boilerplate `__init__`, `__repr__`, `__eq__`.
- **`@staticmethod` / `@classmethod`**: Change how `self`/`cls` is injected.
- **FastAPI `@app.get("/path")`**: Registers route handlers.
- **`@pytest.mark.parametrize`**: Parameterizes test cases.
- **`@contextmanager`**: Turns a generator into a context manager.
