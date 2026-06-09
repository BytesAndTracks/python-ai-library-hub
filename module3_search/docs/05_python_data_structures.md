# Python Data Structures: Lists, Dicts, Sets, and Beyond

## Built-in Sequences

### Lists

Lists are mutable, ordered sequences. CPython implements them as dynamic arrays.

```python
# Creation
numbers = [1, 2, 3, 4, 5]
matrix = [[1, 2], [3, 4], [5, 6]]

# Slicing: list[start:stop:step]
evens = numbers[::2]       # [1, 3, 5]
reversed_list = numbers[::-1]  # [5, 4, 3, 2, 1]

# Methods
numbers.append(6)           # O(1) amortized
numbers.insert(0, 0)        # O(n) — shifts elements
numbers.pop()               # O(1) from end
numbers.pop(0)              # O(n) from arbitrary position
numbers.sort(reverse=True)  # In-place, Timsort, O(n log n)
sorted_copy = sorted(numbers)  # Returns new list
```

**Performance**: `append` and `pop` from the end are O(1). `insert(0, x)` and `pop(0)` are O(n) — use `collections.deque` if you need efficient operations from both ends.

### Tuples

Immutable ordered sequences. Slightly faster than lists for iteration and use less memory.

```python
point = (3.0, 4.0)
x, y = point  # Unpacking

# Named tuples for readable code
from collections import namedtuple
Point = namedtuple("Point", ["x", "y"])
p = Point(3.0, 4.0)
print(p.x, p.y)  # Attribute access
```

Prefer tuples for records with fixed fields, heterogeneous data, and as dict keys.

## Dictionaries

Python 3.7+ guarantees insertion-order preservation. CPython's dict uses a hash table with open addressing.

```python
# Creation
book = {"title": "Fluent Python", "author": "Luciano Ramalho", "year": 2022}

# Access patterns
title = book["title"]               # Raises KeyError if missing
title = book.get("title", "N/A")    # Safe access with default
book.setdefault("tags", []).append("python")  # Initialize + mutate in one step

# Iteration
for key, value in book.items():
    print(f"{key}: {value}")

# Merge (Python 3.9+)
defaults = {"lang": "en", "version": 3}
config = defaults | book  # New dict, book values win
defaults |= book           # In-place update
```

### dict.get() vs dict[]

Use `dict.get(key, default)` at system boundaries where the key may be absent. Use `dict[key]` when the key MUST exist — let the `KeyError` surface bugs early.

### collections.defaultdict

```python
from collections import defaultdict

word_positions = defaultdict(list)
for i, word in enumerate("the quick brown fox".split()):
    word_positions[word].append(i)
# No KeyError when the key is first accessed
```

### collections.Counter

```python
from collections import Counter

text = "python is great and python is fun"
word_counts = Counter(text.split())
print(word_counts.most_common(3))
# [('python', 2), ('is', 2), ('great', 1)]
```

## Sets

Unordered collections of unique hashable elements, backed by a hash table.

```python
primes = {2, 3, 5, 7, 11}
evens = {2, 4, 6, 8, 10}

intersection = primes & evens    # {2}
union = primes | evens           # {2, 3, 4, 5, 6, 7, 8, 10, 11}
difference = primes - evens      # {3, 5, 7, 11}
symmetric_diff = primes ^ evens  # Elements in one but not both

# Membership test is O(1) — much faster than list
print(7 in primes)   # True, O(1)
```

Use `frozenset` for immutable sets that can be used as dict keys.

## Specialized Collections

### collections.deque

Double-ended queue with O(1) append and pop from both ends:

```python
from collections import deque

queue = deque(maxlen=3)  # Bounded queue — oldest element drops automatically
queue.append(1)
queue.appendleft(0)
queue.popleft()  # Efficient O(1) — unlike list.pop(0)
```

### heapq — Priority Queue

```python
import heapq

tasks = [(3, "Low priority"), (1, "Critical"), (2, "Medium")]
heapq.heapify(tasks)

while tasks:
    priority, task = heapq.heappop(tasks)
    print(f"[{priority}] {task}")
```

### bisect — Sorted List Operations

```python
import bisect

sorted_list = [1, 3, 5, 7, 9]
position = bisect.bisect_left(sorted_list, 6)  # 3
bisect.insort(sorted_list, 6)  # Insert maintaining sort order
```

## Memory-Efficient Alternatives

- **`array.array`**: Typed array, more memory-efficient than lists for large numeric datasets.
- **`numpy.ndarray`**: For numerical computing — vectorized operations, SIMD acceleration.
- **`pandas.DataFrame`**: Tabular data with powerful groupby, merge, and aggregation.
- **Generators**: `(x**2 for x in range(10**9))` avoids materializing the full sequence in memory.

## Choosing the Right Structure

| Need | Use |
|---|---|
| Ordered, mutable collection | `list` |
| Ordered, immutable record | `tuple` |
| Fast key lookup, ordered (3.7+) | `dict` |
| Unique elements, set operations | `set` |
| FIFO queue, efficient both ends | `deque` |
| Priority scheduling | `heapq` |
| Counting occurrences | `Counter` |
| Missing-key auto-initialization | `defaultdict` |
