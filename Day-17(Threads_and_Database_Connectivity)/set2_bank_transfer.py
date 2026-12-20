from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from queue import Queue
from threading import Lock, Thread
from time import perf_counter, sleep
import os
import random


class TransferError(Exception):
    pass


class InsufficientFundsError(TransferError):
    pass


class AccountNotFoundError(TransferError):
    pass


@dataclass
class Account:
    account_id: int
    balance: Decimal


class BankLedger:
    """Shared in-memory balances; lock protects check + debit + credit."""
    def __init__(self, balances):
        self.balances = {key: Decimal(str(value)) for key, value in balances.items()}
        self.lock = Lock()

    def transfer(self, source: int, destination: int, amount):
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        with self.lock:
            if source not in self.balances or destination not in self.balances:
                raise AccountNotFoundError("Account does not exist")
            if self.balances[source] < amount:
                raise InsufficientFundsError("Insufficient funds")
            self.balances[source] -= amount
            self.balances[destination] += amount
            return self.balances[source], self.balances[destination]

    def total(self):
        with self.lock:
            return sum(self.balances.values(), Decimal("0.00"))


def show_race_condition():
    """Intentionally unsafe read-modify-write demonstrates a lost update."""
    balance = {"value": 1000}
    def unsafe_debit():
        current = balance["value"]
        sleep(0.0001)
        balance["value"] = current - 1

    threads = [Thread(target=unsafe_debit) for _ in range(100)]
    for t in threads: t.start()
    for t in threads: t.join()
    print("Unsafe balance after 100 x Rs.1 debit (expected 900):", balance["value"])

    ledger = BankLedger({1: 1000, 2: 0})
    threads = [Thread(target=lambda: ledger.transfer(1, 2, 1)) for _ in range(100)]
    for t in threads: t.start()
    for t in threads: t.join()
    print("Locked balance:", ledger.balances, "| total:", ledger.total())


def cpu_work(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i % 97
    return total


def io_work(_):
    sleep(0.02)
    return 1


def compare_executors():
    jobs = list(range(8))
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(io_work, jobs))
    thread_io = perf_counter() - start

    start = perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(cpu_work, [350_000] * 4))
    thread_cpu = perf_counter() - start

    start = perf_counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(cpu_work, [350_000] * 4))
    process_cpu = perf_counter() - start

    print("\nExecutor timing (seconds; machine-dependent):")
    print(f"{'Workload':<18}{'Executor':<20}{'Time':>10}")
    print(f"{'I/O-bound':<18}{'ThreadPoolExecutor':<20}{thread_io:>10.4f}")
    print(f"{'CPU-bound':<18}{'ThreadPoolExecutor':<20}{thread_cpu:>10.4f}")
    print(f"{'CPU-bound':<18}{'ProcessPoolExecutor':<20}{process_cpu:>10.4f}")
    print("Threads help I/O-bound tasks because they overlap waiting. In standard CPython,")
    print("the GIL limits simultaneous execution of Python bytecode for CPU-bound work;")
    print("processes can use multiple CPU cores, at the cost of process startup/IPC.")


class TransferService:
    """SQL Server transaction implementation using one connection per call."""
    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def transfer(self, source_id, destination_id, amount):
        connection = self.connection_factory()
        try:
            cursor = connection.cursor()
            try:
                cursor.execute("BEGIN TRANSACTION")
                cursor.execute(
                    "DECLARE @status NVARCHAR(30); "
                    "EXEC dbo.usp_TransferFunds ?, ?, ?, @status OUTPUT; "
                    "SELECT @status AS transfer_status",
                    source_id, destination_id, str(amount)
                )
                row = cursor.fetchone()
                status = row[0] if row else "UNKNOWN"
                if status != "SUCCESS":
                    raise TransferError(f"Stored procedure status: {status}")
                connection.commit()
                return status
            finally:
                cursor.close()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def call_transfer_procedure(connection, source_id, destination_id, amount):
    """Call the procedure with OUTPUT status and translate non-success status."""
    cursor = connection.cursor()
    try:
        cursor.execute(
            "DECLARE @status NVARCHAR(30); "
            "EXEC dbo.usp_TransferFunds ?, ?, ?, @status OUTPUT; "
            "SELECT @status AS transfer_status",
            source_id, destination_id, str(amount)
        )
        row = cursor.fetchone()
        status = row[0] if row else "UNKNOWN"
        if status != "SUCCESS":
            connection.rollback()
            raise TransferError(f"Stored procedure status: {status}")
        connection.commit()
        return status
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def queue_worker(request_queue: Queue, connection_factory, results: list, result_lock: Lock):
    """Worker thread owns a DB connection for its lifetime."""
    connection = connection_factory()
    try:
        while True:
            item = request_queue.get()
            try:
                if item is None:
                    return
                source, destination, amount = item
                cursor = connection.cursor()
                try:
                    cursor.execute(
                        "DECLARE @status NVARCHAR(30); "
                        "EXEC dbo.usp_TransferFunds ?, ?, ?, @status OUTPUT; "
                        "SELECT @status",
                        source, destination, str(amount)
                    )
                    row = cursor.fetchone()
                    status = row[0] if row else "UNKNOWN"
                    if status != "SUCCESS":
                        connection.rollback()
                        result = ("ERROR", status)
                    else:
                        connection.commit()
                        result = ("OK", status)
                except Exception as exc:
                    connection.rollback()
                    result = ("ERROR", type(exc).__name__)
                finally:
                    cursor.close()
                with result_lock:
                    results.append(result)
            finally:
                request_queue.task_done()
    finally:
        connection.close()


def offline_demo():
    print("BANK TRANSFER CONCURRENCY DEMO")
    show_race_condition()
    ledger = BankLedger({101: "1000.00", 202: "250.00"})
    ledger.transfer(101, 202, "125.00")
    print("\nSuccessful transfer balances:", ledger.balances)
    before = dict(ledger.balances)
    try:
        ledger.transfer(101, 202, "5000.00")
    except InsufficientFundsError as exc:
        print("Failed transfer rolled back:", exc)
    print("Balances unchanged after failure:", before == ledger.balances)
    compare_executors()
    print("\nQueue pattern: producer threads enqueue (source, destination, amount);")
    print("worker threads dequeue requests and perform DB operations with owned connections.")


def main():
    offline_demo()
    print("\nReal SQL Server transaction, stored procedure and Queue worker are in this module.")
    print("Configure SQLSERVER_CONNECTION_STRING and run the SQL scripts before DB mode.")


if __name__ == "__main__":
    main()
