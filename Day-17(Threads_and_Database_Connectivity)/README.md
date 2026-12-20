# Hexaware Day 17 – Threads and Database Connectivity (pyodbc and pymongo)

Complete assignment solutions for Set 1, Set 2 and Set 3. The project includes runnable offline demonstrations, SQL Server setup scripts, MongoDB setup commands, source code, sample outputs and this single README.

## Project structure

```text
Hexaware_Day17_Assignment_Solutions/
├── set1_order_service.py
├── set2_bank_transfer.py
├── set3_learner_feedback.py
├── README.md
├── sql/
│   ├── 01_sqlserver_setup.sql
│   └── 02_mongodb_setup.js
└── outputs/
    ├── set1_output.txt
    ├── set2_output.txt
    └── set3_output.txt
```

## 1. Environment setup

Recommended: Python 3.10 or later.

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

Packages:
- `pyodbc`: SQL Server ODBC connectivity.
- `pymongo`: MongoDB client.

Install a Microsoft SQL Server ODBC Driver (17 or 18) on the machine if using SQL Server. Start SQL Server and MongoDB services before live database execution.

### Database configuration

Set environment variables rather than hardcoding credentials:

PowerShell example (replace values locally; do not commit real passwords):

```powershell
$env:SQLSERVER_CONNECTION_STRING="DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=Day17Practice;Trusted_Connection=yes;TrustServerCertificate=yes;"
$env:MONGODB_URI="mongodb://localhost:27017"
```

If SQL authentication is used, use a local secret manager/environment variable and never print the connection string.

### Create database objects

1. Create a practice database in SQL Server, for example `Day17Practice`.
2. Open `sql/01_sqlserver_setup.sql` in SSMS and execute it in that database. It creates order/product tables, the order summary view, bank accounts and transfer procedure, and learner/progress tables and view.
3. Run `sql/02_mongodb_setup.js` in `mongosh`. It creates the feedback and activity-log indexes and inserts one sample feedback document.

The SQL setup script is destructive for the named practice tables: it drops and recreates those objects. Use a dedicated practice database, not production.

## 2. Run the assignments

Offline demos (no database server required):

```bash
py set1_order_service.py
py set2_bank_transfer.py
py set3_learner_feedback.py
```

The offline demos prove the key business logic and concurrency concepts. The real `pyodbc` and `pymongo` repository/DAO implementations are included in the same files. The SQL Server setup scripts provide the database objects they call.

---

# Set 1 – Order Service Persistence Layer

## Requirements implemented

1. `OrderDAO` implements `create`, `get_by_id`, `update_status`, `delete` and `list_orders` using parameterized `pyodbc` statements and a cursor context manager.
2. `place_order()` calls `dbo.usp_PlaceOrder`. If the procedure reports insufficient stock, Python rolls back and raises `InsufficientStockError`.
3. SQL injection is demonstrated safely: the code prints an unsafe string-building example but does not execute it. It executes the safe query with a `?` parameter placeholder.
4. `read_summary()` demonstrates `fetchone()`, `fetchmany(5)` and `fetchall()` against `dbo.vw_order_summary`.
5. `ThreadPoolExecutor` submits 20 concurrent orders. `thread_order_worker()` uses `threading.local()` so each worker thread creates and reuses its own database connection.

## Why one connection per thread?

A pyodbc connection/cursor should not be concurrently shared by multiple worker threads. Each thread gets its own connection and cursor, avoiding interleaved transactions, cursor state collisions and unsafe simultaneous use. A connection pool can reduce connection setup overhead, but a checked-out connection must still be exclusively owned during an operation.

## Cursor memory comparison

| Method | Result | Memory |
|---|---|---|
| `fetchone()` | One row | Lowest |
| `fetchmany(5)` | Up to five rows | Bounded batch |
| `fetchall()` | All remaining rows | Can be high for large result sets |

---

# Set 2 – Bank Transfer Service with Concurrency

## Requirements implemented

1. `show_race_condition()` intentionally demonstrates an unsafe shared read-modify-write balance update. The corrected `BankLedger.transfer()` protects the balance check, debit and credit as one critical section using `threading.Lock`.
2. `compare_executors()` measures I/O-bound work with `ThreadPoolExecutor` and CPU-bound work with both `ThreadPoolExecutor` and `ProcessPoolExecutor`.
3. `TransferService` uses pyodbc to begin a transaction, call the transfer stored procedure, inspect its OUTPUT status, commit on success and roll back on failure.
4. `call_transfer_procedure()` demonstrates stored-procedure OUTPUT status handling.
5. `queue_worker()` consumes transfer requests from `queue.Queue`; each worker owns its database connection for its lifetime and calls `task_done()` for every dequeued item.

## GIL explanation

In standard CPython, the Global Interpreter Lock (GIL) allows only one thread at a time to execute Python bytecode in a process. Threads are useful for I/O-bound tasks because a thread can wait for database/network I/O while another runs. CPU-bound pure-Python work generally does not scale across cores with threads; `ProcessPoolExecutor` uses separate processes and can execute on multiple cores, with extra process startup and inter-process communication cost.

## Race condition and lock

A race occurs when threads read the same old balance and then overwrite each other's updates. `Lock` makes the complete check-and-update operation atomic from the application's point of view. For a real database, use a transaction and appropriate SQL locking/isolation as well; a Python lock cannot coordinate multiple application servers.

---

# Set 3 – Learner Feedback & Activity Store

## Responsibilities

| SQL Server (relational) | MongoDB (document) |
|---|---|
| Learner identity | Learner feedback |
| Course/progress records | Activity/event log documents |
| Structured progress view | Flexible comment/rating/event fields |
| Joins, constraints and transactions | Document queries and secondary indexes |

## Requirements implemented

1. `FeedbackRepository` uses `pymongo.MongoClient` and implements `insert_one`, `find` with filter/projection, `update_one` and `delete_one`.
2. `LearnerDAO` uses pyodbc and a parameterized query against `dbo.vw_learner_progress`.
3. `LearnerActivityService.get_learner_activity()` combines SQL progress and MongoDB feedback into one service response.
4. `create_indexes()` creates a compound learner/date index and a course index. The MongoDB setup script also creates indexes for activity logs.
5. `concurrent_feedback_load()` loads feedback for 50 learners using `ThreadPoolExecutor` and measures elapsed time.
6. `connect_mongo_with_retry()` uses bounded retries and connection/socket timeouts. Error messages report exception type only; the MongoDB URI and credentials are never logged.

## Index purpose

- `{learner_id: 1, created_at: -1}` supports retrieving a learner's latest feedback efficiently.
- `{course_id: 1}` supports course-level feedback filters.
- Activity-log indexes support learner timeline queries and event-type/time filtering.

## Connection failure handling

The MongoDB connection helper retries a limited number of times, applies server-selection, connect and socket timeouts, closes failed clients, and raises `ConnectionUnavailableError` with the original exception chained. Do not log connection strings, usernames, passwords or URI query parameters.


---
