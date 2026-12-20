# Hexaware Day 13 Assignment – Protocols, Special Methods and String Handling

Complete solutions for Set 1, Set 2 and Set 3. Each set is independently executable.

## Project files

| File | Contents |
|---|---|
| `set1_customer_deduplication.py` | Customer equality, hashing, representations, dataclass, NamedTuple, string cleaning, Protocol notifiers, constructors |
| `set2_invoice_formatter.py` | Invoice formatting, string-building benchmark, `str`/`repr`, `Final`, Printable Protocol |
| `set3_attendance_report.py` | Learner/Course dictionary keys, attendance parsing, report formatting, frozen dataclass |
| `README.md` | All explanations, sample output guidance, design notes and deliverables |

## Requirements and execution

- Python 3.9 or later.
- No third-party packages are required.
- Open a terminal in this folder and run:

```bash
py set1_customer_deduplication.py
py set2_invoice_formatter.py
py set3_attendance_report.py
```

On macOS/Linux, use `python3` instead of `py`.

---

# Set 1 – Customer Master De-duplication

## What is implemented

1. `Customer.__eq__` compares customers using the normalised email address.
2. `Customer.__hash__` hashes that same normalised email. A set therefore removes records with equivalent emails.
3. `__repr__` gives a developer-oriented representation; `__str__` gives a readable customer display.
4. `CustomerData` is a `@dataclass(frozen=True)`.
5. `CustomerTuple` is a `NamedTuple`. Both immutable representations are instantiated and compared in the demonstration.
6. `clean_name()` strips extra spaces, splits the full name and normalises the words. `mask_phone()` hides all but the last four digits.
7. String immutability is shown with `replace()`, which creates a new string. `sys.intern()` demonstrates string interning.
8. `Notifier` is a `typing.Protocol`; `EmailNotifier` and `SmsNotifier` satisfy it without inheriting from it.
9. `CustomerFactory.from_csv_line()` is a classmethod alternative constructor. `is_valid_email()` is a static validation helper.

## Equality and hash consistency

The important rule is: if `a == b` is true, then `hash(a) == hash(b)` must also be true. Both methods use the same case-normalised email value. This is necessary for correct set and dictionary behaviour. Do not hash a mutable field that can change after an object is inserted into a set.

## Frozen dataclass versus NamedTuple

| Feature | Frozen dataclass | NamedTuple |
|---|---|---|
| Mutability | Immutable after initialisation | Immutable |
| Field access | Named attributes | Named attributes and tuple indexes |
| Tuple behaviour | Not a tuple | Is a tuple |
| Defaults | Supports field defaults | Supports defaults for trailing fields |
| Typical use | Structured value object | Lightweight tuple-like record |

The program prints shallow `sys.getsizeof()` values as a simple memory observation. These are not complete deep-memory measurements and can vary by Python build.

## Protocol versus inheritance

A Protocol uses structural typing: a class satisfies the contract when it provides the required method with a compatible signature. `EmailNotifier` and `SmsNotifier` both implement `send()` but do not inherit from `Notifier`.

---

# Set 2 – Invoice Text Formatter

## What is implemented

1. Builds 1,000 invoice-line strings using `+=`, `"\n".join()` and `io.StringIO()`.
2. Measures each builder with `time.perf_counter()` over repeated runs and prints a timing table. Results depend on hardware, Python version and system load.
3. Formats invoice columns with f-strings, alignment, thousands separators and the rupee symbol.
4. Uses a triple-quoted template for the complete invoice.
5. Implements `__str__` for readable user output and `__repr__` for developer/debug output in both `Invoice` and `InvoiceLine`.
6. Declares `TAX_RATE: Final[float] = 0.18`.
7. Defines a `Printable` Protocol and demonstrates it with two unrelated classes: `InvoiceText` and `ShippingLabel`.

## String building comparison

| Method | How it works | Notes |
|---|---|---|
| `+=` | Repeatedly appends to a string | Repeated immutable-string creation can be inefficient for large workloads |
| `join()` | Joins an iterable of strings | Usually a strong choice when all pieces are already available |
| `StringIO` | Writes pieces to an in-memory text stream | Useful for incremental construction |

The program runs a benchmark on the local machine rather than claiming a universal timing winner. It prints the measured seconds for all three approaches.

## `str()` versus `repr()`

- `str(obj)` is intended to be readable for end users.
- `repr(obj)` is intended to be unambiguous and useful for debugging, and normally exposes field values.

## `Final` and type checkers

`Final` tells static type checkers that a name should not be reassigned. Python itself does not enforce this annotation at runtime. The source includes a commented reassignment example:

```python
TAX_RATE = 0.20  
```

To check it, install and run a type checker separately, for example `python -m pip install mypy` followed by `mypy set2_invoice_formatter.py`. A type checker may report other typing issues depending on its version and configuration; the intended demonstration is the reassignment of `TAX_RATE`.

## Protocol

`InvoiceText` and `ShippingLabel` are unrelated classes. Both provide `to_text()`, so both satisfy `Printable` structurally. No common base class is required.

---

# Set 3 – Attendance Report Generator

## What is implemented

1. `Learner` and `Course` implement `__eq__`, `__hash__` and `__repr__`.
2. Learners compare by normalised learner ID; courses compare by normalised course code. Both are demonstrated as dictionary keys.
3. The report uses `center()`, `ljust()`, `rjust()` and `format`-style f-string formatting to create aligned columns and a percentage.
4. `parse_attendance_lines()` parses records in the required `L101|Asha|2024-03-01|P` format and collects malformed rows with line number and reason.
5. `AttendanceRecord` is an immutable `@dataclass(frozen=True)`. An attempted field update is caught and displayed as rejected.
6. `Learner.validate_learner_id()` is a static method; `Learner.from_dict()` is a classmethod constructor.

## Input format

Each non-empty source line must have exactly four pipe-separated fields:

```text
LearnerID|LearnerName|YYYY-MM-DD|P-or-A
```

Example:

```text
L101|Asha|2024-03-01|P
L102|Ravi|2024-03-01|A
```

`P` means Present and `A` means Absent. Invalid IDs, dates, empty names, invalid status values and incorrect field counts are reported as malformed lines rather than stopping the complete batch.

## Dictionary key consistency

`Learner` uses `learner_id` for both equality and hashing. `Course` uses `course_code` for both. This ensures that equivalent objects can retrieve the same dictionary entry. These key fields should not be mutated after an object is used as a dictionary key.



