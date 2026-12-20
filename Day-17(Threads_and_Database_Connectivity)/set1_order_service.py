from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import Decimal
import os
import threading
import time
from typing import Any, Iterator


class OrderError(Exception):
    """Base order-service exception."""


class OrderNotFoundError(OrderError):
    pass


class InsufficientStockError(OrderError):
    pass


class DatabaseOperationError(OrderError):
    pass


@dataclass
class Order:
    order_id: int
    customer_name: str
    product_id: int
    quantity: int
    status: str
    total_amount: Decimal


class OrderDAO:
    """SQL Server DAO. A connection is owned by each DAO instance/thread."""

    def __init__(self, connection):
        self.connection = connection

    @contextmanager
    def cursor(self):
        cur = self.connection.cursor()
        try:
            yield cur
        finally:
            cur.close()

    def create(self, customer_name: str, product_id: int, quantity: int, total_amount: Decimal):
        sql = """
            INSERT INTO dbo.Orders(customer_name, product_id, quantity, status, total_amount)
            OUTPUT INSERTED.order_id
            VALUES (?, ?, ?, 'PLACED', ?)
        """
        with self.cursor() as cur:
            cur.execute(sql, customer_name, product_id, quantity, str(total_amount))
            order_id = cur.fetchone()[0]
        self.connection.commit()
        return int(order_id)

    def get_by_id(self, order_id: int):
        with self.cursor() as cur:
            cur.execute("""
                SELECT order_id, customer_name, product_id, quantity, status, total_amount
                FROM dbo.Orders WHERE order_id = ?
            """, order_id)
            row = cur.fetchone()
        return Order(*row) if row else None

    def update_status(self, order_id: int, status: str):
        with self.cursor() as cur:
            cur.execute(
                "UPDATE dbo.Orders SET status = ? WHERE order_id = ?",
                status, order_id
            )
            changed = cur.rowcount
        self.connection.commit()
        if not changed:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return changed

    def delete(self, order_id: int):
        with self.cursor() as cur:
            cur.execute("DELETE FROM dbo.Orders WHERE order_id = ?", order_id)
            changed = cur.rowcount
        self.connection.commit()
        return changed

    def list_orders(self):
        with self.cursor() as cur:
            cur.execute("""
                SELECT order_id, customer_name, product_id, quantity, status, total_amount
                FROM dbo.Orders ORDER BY order_id
            """)
            rows = cur.fetchall()
        return [Order(*row) for row in rows]

    def place_order(self, customer_name: str, product_id: int, quantity: int):
        """Call stored procedure and roll back if stock is insufficient."""
        try:
            with self.cursor() as cur:
                cur.execute(
                    "EXEC dbo.usp_PlaceOrder @CustomerName=?, @ProductId=?, @Quantity=?",
                    customer_name, product_id, quantity
                )
                row = cur.fetchone()
            if row and str(row[1]).upper() == "INSUFFICIENT_STOCK":
                self.connection.rollback()
                raise InsufficientStockError(str(row[2]))
            self.connection.commit()
            return row
        except InsufficientStockError:
            raise
        except Exception as exc:
            self.connection.rollback()
            raise DatabaseOperationError("Could not place order") from exc

    def read_summary(self, mode: str = "all"):
        """Demonstrate fetchone/fetchmany/fetchall against the summary view."""
        if mode not in {"one", "many", "all"}:
            raise ValueError("mode must be one, many or all")
        with self.cursor() as cur:
            cur.execute("SELECT order_id, customer_name, status, total_amount FROM dbo.vw_order_summary")
            if mode == "one":
                return cur.fetchone()
            if mode == "many":
                return cur.fetchmany(5)
            return cur.fetchall()


def demonstrate_sql_injection_safety(connection):
    """Unsafe string formatting is shown only as an example, never executed."""
    malicious = "x' OR 1=1 --"
    unsafe_example = (
        "SELECT * FROM dbo.Orders WHERE customer_name = "
        f"'{malicious}'"
    )
    print("Unsafe string-built SQL (do not execute):", unsafe_example)
    cur = connection.cursor()
    try:
        cur.execute(
            "SELECT order_id, customer_name FROM dbo.Orders WHERE customer_name = ?",
            malicious
        )
        safe_rows = cur.fetchall()
        print("Parameterized query result count:", len(safe_rows))
    finally:
        cur.close()


def connection_string_from_env():
    """Read connection configuration without printing credentials."""
    value = os.getenv("SQLSERVER_CONNECTION_STRING")
    if not value:
        raise RuntimeError("Set SQLSERVER_CONNECTION_STRING before real DB mode")
    return value


def connect_sql_server():
    try:
        import pyodbc
    except ImportError as exc:
        raise RuntimeError("Install requirements.txt to use SQL Server mode") from exc
    return pyodbc.connect(connection_string_from_env(), autocommit=False)


_thread_local = threading.local()


def thread_order_worker(order_number: int):
    if not hasattr(_thread_local, "connection"):
        _thread_local.connection = connect_sql_server()
        _thread_local.dao = OrderDAO(_thread_local.connection)
    dao = _thread_local.dao
    return dao.place_order(f"ConcurrentCustomer{order_number}", 1, 1)


class MemoryOrderDAO:
    """Small deterministic stand-in used only for offline demonstration."""
    def __init__(self, stock=30):
        self.stock = stock
        self.orders = {}
        self.next_id = 1
        self.lock = threading.Lock()

    def place_order(self, name, product_id, quantity):
        with self.lock:
            if quantity > self.stock:
                raise InsufficientStockError("Insufficient stock")
            order_id = self.next_id
            self.next_id += 1
            self.stock -= quantity
            order = Order(order_id, name, product_id, quantity, "PLACED",
                          Decimal(quantity * 100))
            self.orders[order_id] = order
            return order


def offline_demo():
    print("OFFLINE ORDER DAO DEMO")
    dao = MemoryOrderDAO(stock=4)
    first = dao.place_order("Asha", 1, 2)
    print("Created:", first)
    try:
        dao.place_order("Bala", 1, 5)
    except InsufficientStockError as exc:
        print("Rollback/business rejection:", exc)
    print("Remaining stock:", dao.stock)
    print("SQL injection safety: use ? placeholders and pass values separately.")
    print("View fetch methods: fetchone() = one row; fetchmany(5) = batch; "
          "fetchall() = all rows (highest memory use).")


def main():
    if os.getenv("RUN_SQLSERVER_DEMO") == "1":
        connection = connect_sql_server()
        try:
            dao = OrderDAO(connection)
            print("Existing orders:", dao.list_orders())
            demonstrate_sql_injection_safety(connection)
        finally:
            connection.close()
        with ThreadPoolExecutor(max_workers=10) as pool:
            futures = [pool.submit(thread_order_worker, n) for n in range(1, 21)]
            for future in as_completed(futures):
                print("Concurrent order result:", future.result())
    else:
        offline_demo()
        print("\nTo use SQL Server, run sql/01_sqlserver_setup.sql,")
        print("set SQLSERVER_CONNECTION_STRING, then set RUN_SQLSERVER_DEMO=1.")


if __name__ == "__main__":
    main()
