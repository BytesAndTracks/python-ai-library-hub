# Object-Oriented Programming in Python

## Classes and Instances

Python's object-oriented model is based on classes that serve as blueprints for objects (instances). Everything in Python is an object — including integers, functions, and classes themselves.

```python
class Animal:
    """Base class for all animals."""

    kingdom: str = "Animalia"  # class variable shared by all instances

    def __init__(self, name: str, species: str) -> None:
        self.name = name        # instance variable
        self.species = species

    def speak(self) -> str:
        raise NotImplementedError("Subclasses must implement speak()")

    def __repr__(self) -> str:
        return f"Animal(name={self.name!r}, species={self.species!r})"
```

## Inheritance

Python supports single and multiple inheritance. Use `super()` to call the parent class's methods.

```python
class Dog(Animal):
    def __init__(self, name: str, breed: str) -> None:
        super().__init__(name, species="Canis lupus familiaris")
        self.breed = breed

    def speak(self) -> str:
        return f"{self.name} says: Woof!"
```

Multiple inheritance uses the C3 linearization algorithm (MRO) to determine method resolution order. Inspect it with `ClassName.__mro__`.

## Encapsulation and Properties

Python uses naming conventions rather than access modifiers. A single underscore `_name` signals "internal use" while double underscore `__name` triggers name mangling.

```python
class BankAccount:
    def __init__(self, initial_balance: float) -> None:
        self._balance = initial_balance  # protected by convention

    @property
    def balance(self) -> float:
        """Read-only balance property."""
        return self._balance

    @balance.setter
    def balance(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = amount
```

## Dunder (Magic) Methods

Special methods surrounded by double underscores customize class behavior:

```python
class Vector:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __add__(self, other: "Vector") -> "Vector":
        return Vector(self.x + other.x, self.y + other.y)

    def __abs__(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __repr__(self) -> str:
        return f"Vector({self.x}, {self.y})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x == other.x and self.y == other.y
```

Key dunder methods: `__init__`, `__repr__`, `__str__`, `__len__`, `__getitem__`, `__setitem__`, `__contains__`, `__iter__`, `__next__`, `__enter__`, `__exit__`.

## Abstract Base Classes

Use `abc.ABC` and `@abstractmethod` to define interfaces that subclasses must implement:

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        ...

    @abstractmethod
    def perimeter(self) -> float:
        ...

class Circle(Shape):
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def area(self) -> float:
        import math
        return math.pi * self.radius ** 2

    def perimeter(self) -> float:
        import math
        return 2 * math.pi * self.radius
```

## Dataclasses

`@dataclass` auto-generates `__init__`, `__repr__`, and `__eq__` from field annotations:

```python
from dataclasses import dataclass, field
from datetime import date

@dataclass(frozen=True)  # immutable instances
class Book:
    title: str
    author: str
    year: int
    tags: list[str] = field(default_factory=list)
```

Use `frozen=True` for hashable, immutable value objects. Use `@dataclass(order=True)` to auto-generate comparison operators.

## Class Methods and Static Methods

```python
class Date:
    def __init__(self, year: int, month: int, day: int) -> None:
        self.year, self.month, self.day = year, month, day

    @classmethod
    def from_string(cls, date_str: str) -> "Date":
        """Alternative constructor from 'YYYY-MM-DD' string."""
        year, month, day = map(int, date_str.split("-"))
        return cls(year, month, day)

    @staticmethod
    def is_leap_year(year: int) -> bool:
        """Pure utility — doesn't need access to class or instance."""
        return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
```
