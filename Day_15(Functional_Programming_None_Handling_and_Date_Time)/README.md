# Hexaware Day 15 Assignment – Functional Programming, None-Handling and Date-Time

Complete Python solutions for Set 1, Set 2 and Set 3. This README documents all implementations, design choices, run commands and deliverables.

## Project structure

```text
Hexaware_Day15_Assignment_Solutions/
├── set1_order_validation.py
├── set2_fee_discount_engine.py
├── set3_invoice_datetime.py
└── README.md
```

## Requirements and execution

- Python 3.10 or newer is recommended.
- No third-party packages are required.
- `zoneinfo` uses the system time-zone database. Windows installations with a missing time-zone database may need the standard `tzdata` package (`py -m pip install tzdata`).

Run each set:

```bash
py set1_order_validation.py
py set2_fee_discount_engine.py
py set3_invoice_datetime.py
```

Use `python` or `python3` instead of `py` if that is the command configured on your computer.

---

# Set 1 – Order Validation Rules

## Business rules

Five small callable validators are defined:
1. `amount_positive`: order amount must be greater than zero.
2. `valid_pincode`: pincode must contain exactly six digits.
3. `stock_available`: stock must be available.
4. `coupon_not_expired`: coupon expiry days must be zero or positive.
5. `payment_mode_allowed`: payment must be UPI, CARD, NETBANKING or COD.

## Functional composition

- `and_(*predicates)` combines validators; all must pass.
- `or_(*predicates)` accepts an order when at least one predicate passes.
- `not_(predicate)` negates a predicate.
- `filter()` applies the combined rule to the 10 sample orders.
- `map()` extracts accepted order amounts.
- `functools.reduce()` calculates the total payable amount and highest accepted order value.
- `functools.partial()` creates tax calculators for TN, KA and MH with different configured rates.

## None-handling

`find_order_by_id()` uses a guard clause and returns `Order | None` (expressed as `Optional[Order]`). The caller checks for `None` before accessing order fields.

`Result` is a small result-style wrapper containing either a value or an error message. The walrus operator (`:=`) binds a lookup result and checks it in the same `if` statement.



# Set 2 – Fee and Discount Engine

## Callable discount rules

`DiscountRule` is a callable class. Its `__call__()` method applies its configured percentage only when its eligibility function returns true.

Three configured rules:
- Early bird: 10% when registration is at least 30 days early.
- Sibling: 5% when at least two siblings are enrolled.
- Scholarship: 20% when the student has a scholarship.

The rules are applied in this explicit sequence: early bird, sibling, scholarship. Each discount applies to the remaining amount, not the original fee.

## Functional refactoring

`calculate_fee_imperative()` is the original loop-based procedure. `calculate_fee_functional()` uses `functools.reduce()` to apply the same callable rules. Both produce the same result.

The program also demonstrates a list comprehension and `map()` with a lambda.

## Callable references

- `str.casefold` is passed as a bound method to `sorted()`.
- `float` and `int` constructor references are passed to `map()`.
- A dictionary dispatch table maps rule names to callable `DiscountRule` objects.

## Closure late binding

A lambda created in a loop captures the loop variable, not its value at each iteration. Therefore, the incorrect example makes all lambdas use the final rate (15%).

The fixed example binds the current rate as a default argument: `lambda value, rate=rate: value * rate`.

---

# Set 3 – Invoice Due-Date and Time-Zone Calculator

## Due dates and overdue days

The due date is the invoice date plus 30 calendar days. An invoice is overdue only when the as-of date is later than its due date. The overdue-day count is never negative.

## Time-zone conversion

`zoneinfo.ZoneInfo` represents the named time zones. The examples convert one timezone-aware instant between:
- UTC
- Asia/Kolkata
- America/New_York

The conversion function rejects naive datetimes because a naive datetime does not identify an unambiguous global instant. Use timezone-aware values for conversion and cross-region scheduling.

## Next working day

`next_working_day()` starts with the day after the supplied date and skips Saturday, Sunday and dates in the supplied holiday set.

## Optional invoice lookup

`find_invoice_by_id()` returns `Optional[Invoice]`. A guard clause checks for `None` before invoice fields are accessed.

## Overdue sorting

The overdue list is sorted by:
1. Number of overdue days, descending.
2. Invoice amount, descending.
3. Invoice ID, ascending for a deterministic final tie-break.

## Boundary tests

The program checks:
1. Invoice exactly on due date is not overdue.
2. Invoice one day after due date is one day overdue.
3. Weekend skipping.
4. Holiday skipping after a weekend.
5. Time-zone conversion preserves the represented instant.
6. Naive datetime input is rejected.


## Important assumptions

- Set 1 tax rates (TN 5%, KA 8%, MH 6%) are illustrative assignment rates, not statements of actual tax law.
- Set 1 coupon validity is represented by a non-negative `coupon_expiry_days` value.
- Set 2 discounts are sequential and compounded against the remaining fee.
- Set 3 due dates use calendar days, not business days. Business-day skipping is applied only to the next-working-day function.
- All sample orders, students, fees and invoices are fictional test data.
