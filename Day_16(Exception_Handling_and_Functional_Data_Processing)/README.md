# Hexaware Day 16 – Exception Handling and Functional Data Processing

Complete solutions for all three assignment sets, with one README and the sample input/output artifacts.

## Project structure

```text
Hexaware_Day16_Assignment_Solutions/
├── set1_payment_ingestion.py
├── set2_server_log_analytics.py
├── set3_sales_sql_reconciliation.py
├── sql_server_reference.sql
├── data/
│   ├── payments.csv                 # 200 payment rows
│   ├── server.log                   # valid + malformed log 
│   └── sales.csv                    # sales rows including 
└── README.md
```

## Requirements and run commands

- Python 3.10+ recommended.
- No third-party packages are required.
- Run from this folder:

```bash
py set1_payment_ingestion.py
py set2_server_log_analytics.py
py set3_sales_sql_reconciliation.py
```

The programs generate their output files in the project root.

---

# Set 1 – Payment File Ingestion

## Implementation

- Reads the 200-row `data/payments.csv` settlement file with `csv.DictReader`.
- Converts amounts to `Decimal` so currency arithmetic avoids binary floating-point issues.
- Handles missing/malformed/non-positive amounts with `InvalidAmountError`; catches `KeyError` for missing columns and `ValueError` for invalid conversions at row level.
- `InvalidAmountError` is a specialised `ValidationError`; `ValidationError` and `ReconciliationError` both inherit from `PaymentError`.
- Demonstrates exception chaining with `raise ... from exc`, preserving the original `InvalidOperation` as `__cause__`.
- `AuditLog` is a custom context manager. `__exit__` closes the audit file on normal completion or exceptions and returns `False`, so it does not suppress exceptions.
- Uses `Counter` for failures by exception type and `defaultdict(Decimal)` for successful amount totals per payment mode.

## Exception anti-patterns and fixes

| Anti-pattern | Why it is wrong | Correct approach |
|---|---|---|
| `except: pass` | Hides every error, including programming errors, and loses evidence | Catch the expected exception types, log/report the row and continue only when safe |
| `except Exception: return None` | Silently converts unrelated failures into a missing value | Catch a narrow exception, preserve context, and re-raise unexpected errors |


---

# Set 2 – Server Log Analytics

## Implementation

- `parsed_records()` is a generator: it reads the file lazily and yields one parsed record at a time.
- Malformed JSON, missing fields and invalid values are caught per line and yielded as parse-error records; later lines continue processing.
- The valid records are sorted by service and hour before `itertools.groupby()`, because `groupby()` groups consecutive equal keys rather than globally grouping unsorted input.
- `chain()` and `islice()` form a lazy pipeline for the first ten error records.
- `defaultdict(list)` groups response times by service; a dictionary comprehension computes each average.
- `functools.reduce()` computes maximum response time and is checked against built-in `max()`.
- A 100,000-line experiment compares a list comprehension and an explicit loop using `perf_counter()` and `tracemalloc`.

## Comprehension versus loop note

A comprehension is concise and usually fast for a simple transformation. An explicit loop is clearer when it contains multiple branches, validation, logging or side effects. Both examples build a list, so both require memory proportional to the output. For streaming workloads, a generator expression is preferable because it does not retain every result.


---

# Set 3 – Sales Analytics and SQL Reconciliation

## Six analytics functions

1. `revenue_per_category()` – sums quantity × price by category.
2. `top_n_customers()` – ranks customers by total revenue.
3. `partition_high_low_orders()` – partitions order lines into high-value (at least Rs. 5,000) and low-value (below Rs. 5,000) using comprehensions.
4. `month_wise_sales()` – groups revenue by `YYYY-MM`.
5. `repeat_customers()` – uses `Counter` to identify customers with more than one sale row.
6. `average_basket()` – calculates average total value per distinct order.

Additional tasks:
- `statistics.mean()` computes average order value by region.
- Nested dictionary grouping builds `region -> city -> distinct order count`.
- `DataQualityError` is raised for missing price. The row is rejected, recorded and processing continues for subsequent valid rows.
- The result is saved to `sales_python_results.json`.

## SQL reconciliation

`sql_server_reference.sql` contains SQL Server-compatible reference queries for category revenue, month-wise revenue and top-five customers.

The actual Day 6 SQL Server output/data was not attached with this assignment. Therefore, the solution does not invent or claim to reproduce that unavailable report. Instead, Set 3 executes the same category-revenue aggregation against an in-memory SQLite SQL reference using the exact same accepted rows as Python. This makes the reconciliation executable and repeatable. The SQL Server reference query is included so the same check can be run against the Day 6 SQL Server database once its table/data are available.

For exact reconciliation in SQL Server:
- Import the valid rows from `data/sales.csv` into `dbo.Sales`.
- Keep `Price` as `DECIMAL`, not `FLOAT`.
- Exclude/reject missing-price records in both systems.
- Compare identical date ranges, filters, grouping keys and rounding rules.
- A difference can result from different source rows, NULL handling, duplicate handling, decimal precision or filters.

## When a plain loop is better

A plain loop is better when processing needs multiple validation branches, custom exception handling, logging, early exit, mutation of several structures or debugging checkpoints. Comprehensions are best for short, readable transformations and filtering.



