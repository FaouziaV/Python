from collections import deque
from dataclasses import dataclass
from functools import total_ordering
from typing import Generic, TypeVar


@total_ordering
@dataclass
class Product:
    sku: str
    name: str
    category: str
    quantity: int
    unit_price: float

    def __post_init__(self):
        if self.quantity < 0:
            raise ValueError("Stock quantity cannot be negative.")

    def __eq__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sku == other.sku

    def __lt__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sku < other.sku


@dataclass
class Supplier:
    supplier_id: str
    name: str


T = TypeVar("T")


class Repository(Generic[T]):

    def __init__(self):
        self._items: dict[str, T] = {}

    def add(self, key: str, item: T):
        self._items[key] = item

    def get(self, key: str) -> T | None:
        return self._items.get(key)

    def remove(self, key: str) -> bool:
        return self._items.pop(key, None) is not None

    def all(self) -> list[T]:
        return list(self._items.values())


class InventoryManager:
    LOW_STOCK_LIMIT = 5

    def __init__(self):
        self.inventory: dict[str, Product] = {}
        self.recent_movements = deque(maxlen=10)

    def add_product(self, product: Product):
        self.inventory[product.sku] = product
        self.recent_movements.append(
            f"ADD {product.sku}: initial stock {product.quantity}"
        )

    def update_stock(self, sku: str, new_quantity: int):
        if sku not in self.inventory:
            raise KeyError(f"Unknown SKU: {sku}")
        if new_quantity < 0:
            raise ValueError("Stock quantity cannot be negative.")
        old = self.inventory[sku].quantity
        self.inventory[sku].quantity = new_quantity
        self.recent_movements.append(f"UPDATE {sku}: {old} -> {new_quantity}")

    def remove_product(self, sku: str):
        product = self.inventory.pop(sku, None)
        if product is not None:
            self.recent_movements.append(f"REMOVE {sku}: {product.name}")
        return product

    def low_stock_products(self):
        return sorted(
            (p for p in self.inventory.values() if p.quantity <= self.LOW_STOCK_LIMIT),
            key=lambda p: p.sku,
        )

    def sorted_products(self):
        return sorted(
            self.inventory.values(),
            key=lambda p: (p.category, -p.quantity, p.name.casefold()),
        )


def demonstrate_integer_caching():
    small_a = 100
    small_b = 100
    large_a = 1000
    large_b = 1000
    print("Small integers: 100 == 100 ->", small_a == small_b,
          "| 100 is 100 ->", small_a is small_b)
    print("Larger integers: 1000 == 1000 ->", large_a == large_b,
          "| 1000 is 1000 ->", large_a is large_b)
    print("Use == for numeric value comparison. `is` checks object identity; "
          "integer caching is an implementation detail.")


def main():
    manager = InventoryManager()
    products = [
        Product("SKU-105", "Wireless Mouse", "Accessories", 12, 799.0),
        Product("SKU-102", "Keyboard", "Accessories", 4, 1299.0),
        Product("SKU-110", "USB Cable", "Accessories", 30, 199.0),
        Product("SKU-201", "Laptop 14", "Computers", 7, 58999.0),
        Product("SKU-205", "Laptop 15", "Computers", 3, 64999.0),
        Product("SKU-301", "Office Chair", "Furniture", 5, 7999.0),
        Product("SKU-302", "Desk", "Furniture", 9, 11999.0),
        Product("SKU-401", "Webcam", "Electronics", 2, 2499.0),
        Product("SKU-402", "Headset", "Electronics", 18, 1799.0),
        Product("SKU-403", "Speaker", "Electronics", 6, 2999.0),
        Product("SKU-501", "Notebook", "Stationery", 50, 99.0),
        Product("SKU-502", "Marker", "Stationery", 4, 49.0),
    ]
    for product in products:
        manager.add_product(product)

    print("RETAIL INVENTORY MANAGER")
    print(f"\n1) Initial inventory: {len(manager.inventory)} SKU(s)")
    manager.update_stock("SKU-105", 9)
    manager.update_stock("SKU-205", 2)
    removed = manager.remove_product("SKU-403")
    print(f"   Updated SKU-105 and SKU-205; removed {removed.sku}.")
    manager.add_product(Product("SKU-601", "Water Bottle", "Lifestyle", 8, 499.0))
    print("   Added SKU-601.")

    print("\n   Low-stock products (quantity <= 5):")
    for product in manager.low_stock_products():
        print(f"   {product.sku:<8} {product.name:<18} stock={product.quantity}")

    print("\n2) Sorted by category, quantity DESC, name:")
    for product in manager.sorted_products():
        print(f"   {product.category:<12} {product.quantity:>3} "
              f"{product.name:<18} {product.sku}")
    print("   total_ordering comparisons:",
          Product("SKU-102", "Keyboard", "Accessories", 4, 1299) <
          Product("SKU-105", "Mouse", "Accessories", 12, 799))

    print("\n3) Recent stock activity (deque keeps last 10):")
    for movement in manager.recent_movements:
        print("  ", movement)

    print("\n4) Generic Repository[T] for Product and Supplier:")
    product_repo: Repository[Product] = Repository()
    supplier_repo: Repository[Supplier] = Repository()
    product_repo.add("SKU-105", manager.inventory["SKU-105"])
    supplier_repo.add("SUP-01", Supplier("SUP-01", "South Supplies"))
    print("   Product lookup:", product_repo.get("SKU-105"))
    print("   Supplier lookup:", supplier_repo.get("SUP-01"))
    print("   Product repository remove:", product_repo.remove("SKU-105"))

    print("\n5) Integer caching and identity:")
    demonstrate_integer_caching()


if __name__ == "__main__":
    main()
