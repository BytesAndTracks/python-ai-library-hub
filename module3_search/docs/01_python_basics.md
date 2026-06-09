# Python Basics: Variables, Types, and Control Flow

## Introduction

Python is a high-level, interpreted programming language known for its clean syntax and readability. Created by Guido van Rossum and first released in 1991, Python emphasizes code readability and allows programmers to express concepts in fewer lines of code than in C++ or Java.

## Variables and Dynamic Typing

Python uses dynamic typing, meaning you don't need to declare the type of a variable explicitly. The interpreter infers the type at runtime.

```python
name = "Alice"          # str
age = 30                # int
height = 1.75           # float
is_active = True        # bool
scores = [95, 87, 92]   # list
```

Variables in Python are references to objects, not containers for values. When you write `x = 5`, Python creates an integer object `5` and binds the name `x` to it.

## Built-in Data Types

Python provides several built-in types:

- **str**: Immutable sequence of Unicode characters. Supports slicing, formatting with f-strings (`f"Hello, {name}"`), and a rich set of methods like `.upper()`, `.split()`, `.strip()`.
- **int**: Arbitrary-precision integers. Python 3 unified `int` and `long`, so there's no overflow.
- **float**: IEEE 754 double-precision floating-point. Use `decimal.Decimal` for financial calculations to avoid rounding errors.
- **bool**: Subclass of `int`. `True == 1` and `False == 0`.
- **NoneType**: The singleton `None` represents the absence of a value.

## Control Flow

### if / elif / else

```python
def classify_score(score: int) -> str:
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    else:
        return "F"
```

### Loops

Python provides `for` loops for iterating over any iterable and `while` loops for condition-based repetition.

```python
# for loop with enumerate
fruits = ["apple", "banana", "cherry"]
for index, fruit in enumerate(fruits, start=1):
    print(f"{index}. {fruit}")

# while loop
counter = 0
while counter < 5:
    print(counter)
    counter += 1
```

Use `break` to exit a loop early and `continue` to skip the current iteration.

## Comprehensions

List comprehensions provide a concise way to create lists:

```python
squares = [x ** 2 for x in range(10) if x % 2 == 0]
# [0, 4, 16, 36, 64]
```

Dict and set comprehensions follow the same pattern:

```python
word_lengths = {word: len(word) for word in ["python", "is", "great"]}
unique_lengths = {len(word) for word in ["python", "is", "great"]}
```

## Functions

Functions are first-class objects in Python. They can be assigned to variables, passed as arguments, and returned from other functions.

```python
def greet(name: str, greeting: str = "Hello") -> str:
    """Return a personalized greeting.
    
    Args:
        name: The recipient's name.
        greeting: The greeting word (default: "Hello").
    
    Returns:
        A formatted greeting string.
    """
    return f"{greeting}, {name}!"
```

Use `*args` to accept variable positional arguments and `**kwargs` for keyword arguments.

## Exception Handling

```python
try:
    result = 10 / 0
except ZeroDivisionError as exc:
    print(f"Math error: {exc}")
except (TypeError, ValueError) as exc:
    print(f"Type/value error: {exc}")
else:
    print("No exception occurred")
finally:
    print("This always runs")
```

Always catch specific exceptions rather than bare `except:` to avoid masking bugs.
