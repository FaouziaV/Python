"""Set 3 – Sales Analytics and SQL Reconciliation."""
from __future__ import annotations
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from itertools import groupby
from typing import Iterable


class DataQualityError(Exception):
    """Raised when a sales row violates required data-quality rules."""


@dataclass(frozen=True)
class Sale:
    order_id: str
    customer: str
    category: str
    region: str
    city: str
    order_date: str
    quantity: int
    price: float

    @property
    def revenue(self) -> float:
        return self.quantity * self.price


def load_sales(path: str | Path):
    """Reject missing-price rows but continue processing later valid rows."""
    valid: list[Sale] = []
    rejected: list[tuple[int, str]] = []
    with Path(path).open(newline="", encoding="utf-8") as f:
        for line_number, row in enumerate(csv.DictReader(f), start=2):
            try:
                if row.get("price") is None or not row["price"].strip():
                    raise DataQualityError(f"line {line_number}: missing price")
                sale = Sale(
                    order_id=row["order_id"],
                    customer=row["customer"],
                    category=row["category"],
                    region=row["region"],
                    city=row["city"],
                    order_date=row["order_date"],
                    quantity=int(row["quantity"]),
                    price=float(row["price"]),
                )
                if sale.quantity <= 0 or sale.price < 0:
                    raise DataQualityError(f"line {line_number}: invalid quantity/price")
                valid.append(sale)
            except (DataQualityError, ValueError) as exc:
                rejected.append((line_number, str(exc)))
                print(f"DATA QUALITY REJECTED: {exc}")
    return valid, rejected


def revenue_per_category(sales: list[Sale]) -> dict[str, float]:
    totals = defaultdict(float)
    for sale in sales:
        totals[sale.category] += sale.revenue
    return {key: round(value, 2) for key, value in sorted(totals.items())}


def top_n_customers(sales: list[Sale], n: int = 5):
    totals = defaultdict(float)
    for sale in sales:
        totals[sale.customer] += sale.revenue
    return sorted(totals.items(), key=lambda item: (-item[1], item[0]))[:n]


def partition_high_low_orders(sales: list[Sale], threshold: float = 5000):
    high = [sale for sale in sales if sale.revenue >= threshold]
    low = [sale for sale in sales if sale.revenue < threshold]
    return high, low


def month_wise_sales(sales: list[Sale]) -> dict[str, float]:
    totals = defaultdict(float)
    for sale in sales:
        totals[sale.order_date[:7]] += sale.revenue
    return {month: round(total, 2) for month, total in sorted(totals.items())}


def repeat_customers(sales: list[Sale]) -> dict[str, int]:
    counts = Counter(sale.customer for sale in sales)
    return {customer: count for customer, count in sorted(counts.items()) if count > 1}


def average_basket(sales: list[Sale]) -> float:
    per_order = defaultdict(float)
    for sale in sales:
        per_order[sale.order_id] += sale.revenue
    return round(mean(per_order.values()), 2) if per_order else 0.0


def average_order_value_by_region(sales: list[Sale]) -> dict[str, float]:
    per_region_order = defaultdict(lambda: defaultdict(float))
    for sale in sales:
        per_region_order[sale.region][sale.order_id] += sale.revenue
    return {
        region: round(mean(order_values.values()), 2)
        for region, order_values in sorted(per_region_order.items())
    }


def region_city_order_counts(sales: list[Sale]):
    counts = Counter((sale.region, sale.city, sale.order_id) for sale in sales)
    grouped = defaultdict(lambda: defaultdict(set))
    for region, city, order_id in counts:
        grouped[region][city].add(order_id)
    return {
        region: {
            city: len(order_ids)
            for city, order_ids in sorted(cities.items())
        }
        for region, cities in sorted(grouped.items())
    }


def build_report(sales: list[Sale]):
    return {
        "revenue_per_category": revenue_per_category(sales),
        "top_5_customers": top_n_customers(sales, 5),
        "high_value_orders": len(partition_high_low_orders(sales)[0]),
        "low_value_orders": len(partition_high_low_orders(sales)[1]),
        "month_wise_sales": month_wise_sales(sales),
        "repeat_customers": repeat_customers(sales),
        "average_basket": average_basket(sales),
        "average_order_value_by_region": average_order_value_by_region(sales),
        "region_city_order_counts": region_city_order_counts(sales),
    }


def main():
    root = Path(__file__).resolve().parent
    sales, rejected = load_sales(root / "data" / "sales.csv")
    report = build_report(sales)
    print("\nSALES ANALYTICS – PYTHON")
    print(f"Valid rows: {len(sales)} | rejected rows: {len(rejected)}")
    print("\nRevenue per category:", report["revenue_per_category"])
    print("Top 5 customers:", report["top_5_customers"])
    print("High-value orders (>= Rs. 5,000):", report["high_value_orders"])
    print("Low-value orders (< Rs. 5,000):", report["low_value_orders"])
    print("Month-wise sales:", report["month_wise_sales"])
    print("Repeat customers (sale-row count):", report["repeat_customers"])
    print(f"Average basket/order value: Rs. {report['average_basket']:,.2f}")
    print("Average order value by region:", report["average_order_value_by_region"])
    print("Region -> city -> distinct order count:", report["region_city_order_counts"])

    import sqlite3
    con = sqlite3.connect(":memory:")
    con.execute("""CREATE TABLE sales (
        order_id TEXT, customer TEXT, category TEXT, region TEXT, city TEXT,
        order_date TEXT, quantity INTEGER, price REAL
    )""")
    con.executemany(
        "INSERT INTO sales VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [(s.order_id, s.customer, s.category, s.region, s.city,
          s.order_date, s.quantity, s.price) for s in sales],
    )
    sql_rows = con.execute(
        "SELECT category, ROUND(SUM(quantity * price), 2) "
        "FROM sales GROUP BY category ORDER BY category"
    ).fetchall()
    sql_category = {category: revenue for category, revenue in sql_rows}
    con.close()

    print("\nPYTHON VERSUS SQL RECONCILIATION (category revenue)")
    print(f"{'Category':<15} {'Python (Rs.)':>15} {'SQL (Rs.)':>15} {'Difference':>15}")
    for category in sorted(set(report["revenue_per_category"]) | set(sql_category)):
        py_value = report["revenue_per_category"].get(category, 0.0)
        sql_value = sql_category.get(category, 0.0)
        print(f"{category:<15} {py_value:>15,.2f} {sql_value:>15,.2f} {py_value-sql_value:>15,.2f}")
    print("Reconciliation:", "MATCH" if report["revenue_per_category"] == sql_category else "DIFFERENCE")


    (root / "sales_python_results.json").write_text(
        __import__("json").dumps(report, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
