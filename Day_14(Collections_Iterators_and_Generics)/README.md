# Hexaware Day 14 Assignment – Collections, Iterators and Generics

Complete Python solutions for all three sets, with one README covering setup, execution, design decisions and deliverables.

## Project structure

| File | Assignment |
|---|---|
| `set1_support_ticket_queue.py` | Set 1 – Support Ticket Queue |
| `set2_retail_inventory.py` | Set 2 – Retail Inventory Manager |
| `set3_course_waitlist.py` | Set 3 – Course Waitlist |
| `README.md` | Shared documentation for all sets |

## Run the programs

Python 3.9+ is recommended. No third-party packages are required.

```bash
py set1_support_ticket_queue.py
py set2_retail_inventory.py
py set3_course_waitlist.py
```

Use `python` or `python3` instead of `py` if that is the command configured on your computer.

---

# Set 1 – Support Ticket Queue

## Requirements implemented

1. Removes duplicate tickets based on the same normalised user and summary. The earliest ticket is retained.
2. Sorts by priority descending, creation time ascending and ticket number ascending using a key function. `operator.attrgetter` is used to sort by attributes.
3. Uses `heapq` as a priority queue. The tuple `(-priority, created_at, ticket_no, ticket)` ensures higher priorities are popped first and ties are deterministic.
4. Uses `Counter` for category counts and `defaultdict` for per-user counts.
5. Implements `UnresolvedTicketIterator` with `__iter__` and `__next__` to yield only unresolved tickets.
6. Includes 30 sample ticket records, including duplicate user/summary combinations and resolved/unresolved records.

## Collection choices

- `set`/dictionary-based keys: efficient duplicate detection.
- `sorted()` with a tuple key: produces a stable, explicit multi-field order.
- `heapq`: suitable when the highest-priority item must repeatedly be retrieved.
- `Counter`: concise frequency counts.
- `defaultdict(int)`: per-user counts without manually initialising each key.
- Custom iterator: encapsulates filtering and iteration state.

## Tie handling

The heap stores `(-priority, created_at, ticket_no, ticket)`. The negative priority turns Python's min-heap into a highest-priority-first queue. Earlier timestamps and lower ticket numbers break ties. Ticket number is unique in the supplied data, so the heap does not need to compare Ticket objects.

---

# Set 2 – Retail Inventory Manager

## Requirements implemented

1. Stores products in a dictionary keyed by SKU and provides add, update, remove and low-stock listing operations.
2. Sorts by category ascending, stock quantity descending and name ascending using a tuple key.
3. Uses `functools.total_ordering` with `Product.__eq__` and `Product.__lt__`; the natural Product ordering is by SKU.
4. Uses `deque(maxlen=10)` as a recent-activity log. Oldest entries are automatically discarded when more than ten movements are added.
5. Implements generic `Repository[T]` with `TypeVar` and `Generic`, and demonstrates it with both `Product` and `Supplier`.
6. Demonstrates integer value equality (`==`) and object identity (`is`) with small and larger integer examples.

## Collection choices

- `dict`: direct SKU lookup and update.
- `deque(maxlen=10)`: bounded recent history; appending is efficient and the oldest entry is automatically removed.
- `Repository[T]`: reusable typed storage for different object types.
- `total_ordering`: generates the remaining comparison methods from `__eq__` and one ordering method.

## `is` versus `==`

- `==` compares values.
- `is` checks whether two references point to the exact same object.
- CPython commonly caches some small integers, but code must not depend on that implementation detail. Use `==` for numeric comparisons and `is` mainly for identity checks such as `value is None`.

`Final` is not part of this Day 14 set; the generic type requirement is implemented with `TypeVar` and `Generic`.

---

# Set 3 – Course Waitlist

## Requirements implemented

1. Uses `collections.deque` for a FIFO waitlist. When an enrolled learner drops, the learner at the front of the waitlist is promoted first.
2. Removes duplicate learner registrations using a set-like uniqueness check keyed by learner ID and reports the number removed.
3. Sorts the final roster by course ascending, score descending and learner name ascending using a key function. A comparator-style `RankedLearner` class uses `@total_ordering` to demonstrate object comparisons.
4. Implements `batch_generator()` with `yield` to lazily produce learner batches.
5. Uses `frozenset` for mandatory prerequisites and set operations (`<=` and `-`) to check eligibility and identify missing courses.

## Collection choices

- `deque`: fair first-in, first-out promotion.
- `set`/dictionary: remove duplicate learner IDs.
- `sorted(key=...)`: clear and efficient multi-field sorting.
- `total_ordering`: supplies the other comparison operations from `__eq__` and `__lt__`.
- Generator: creates each batch only when requested, reducing extra memory use.
- `frozenset`: immutable prerequisite collection that can safely be shared.

## Waitlist policy

This solution uses FIFO registration order for waitlist promotion, as the assignment asks for a fair waitlist. Score is used to sort the final roster, not to bypass earlier waitlisted learners. If a score-ranked promotion policy is desired, the waitlist policy would need to be changed explicitly.

## Prerequisite logic

For each learner:
- `mandatory <= completed` is true when all required courses are completed.
- `mandatory - completed` returns the missing prerequisite courses.

## Notes

- The sample data, product stock levels, ticket priorities and learner scores are illustrative.
- The waitlist is FIFO; the first learner registered is the first learner promoted.
- The ticket duplicate rule uses normalised user plus normalised summary. It deliberately retains the earliest created ticket.
- All outputs are generated by running the scripts; no external data or packages are needed.
