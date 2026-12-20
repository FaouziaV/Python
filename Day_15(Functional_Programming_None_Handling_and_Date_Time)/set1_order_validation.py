from dataclasses import dataclass
from functools import reduce, partial
from typing import Callable, Optional


@dataclass(frozen=True)
class Order:
    order_id: str
    customer: str
    amount: float
    pincode: str
    stock_available: bool
    coupon_expiry_days: int
    payment_mode: str
    tax_state: str


def amount_positive(order: Order) -> bool:
    return order.amount > 0


def valid_pincode(order: Order) -> bool:
    return len(order.pincode) == 6 and order.pincode.isdigit()


def stock_available(order: Order) -> bool:
    return order.stock_available


def coupon_not_expired(order: Order) -> bool:
    return order.coupon_expiry_days >= 0


def payment_mode_allowed(order: Order) -> bool:
    return order.payment_mode in {"UPI", "CARD", "NETBANKING", "COD"}


def and_(*predicates: Callable[[Order], bool]):
    return lambda item: all(predicate(item) for predicate in predicates)


def or_(*predicates: Callable[[Order], bool]):
    return lambda item: any(predicate(item) for predicate in predicates)


def not_(predicate: Callable[[Order], bool]):
    return lambda item: not predicate(item)


def calculate_tax(rate: float, order: Order) -> float:
    return order.amount * rate


def make_tax_calculator(rate: float):
    return partial(calculate_tax, rate)


@dataclass(frozen=True)
class Result:
    value: Optional[Order] = None
    error: Optional[str] = None

    @property
    def is_success(self) -> bool:
        return self.error is None and self.value is not None


def find_order_by_id(orders: list[Order], order_id: str) -> Optional[Order]:
    for order in orders:
        if order.order_id == order_id:
            return order
    return None


def find_order_result(orders: list[Order], order_id: str) -> Result:
    found = find_order_by_id(orders, order_id)
    if found is None:
        return Result(error=f"Order {order_id} was not found")
    return Result(value=found)


def sample_orders() -> list[Order]:
    return [
        Order("O101", "Asha", 1200, "641001", True, 5, "UPI", "TN"),
        Order("O102", "Ravi", 2500, "560001", True, 0, "CARD", "KA"),
        Order("O103", "Meena", 850, "600017", False, 4, "UPI", "TN"),
        Order("O104", "Kiran", 0, "641002", True, 3, "COD", "TN"),
        Order("O105", "Nila", 4200, "110001", True, -1, "NETBANKING", "DL"),
        Order("O106", "Arun", 1750, "400001", True, 2, "WALLET", "MH"),
        Order("O107", "Divya", 999, "700001", True, 1, "CARD", "WB"),
        Order("O108", "Hari", 3100, "641003", True, 10, "UPI", "TN"),
        Order("O109", "Sara", 560, "ABC123", True, 3, "COD", "TN"),
        Order("O110", "Vijay", 6800, "500001", True, 7, "CARD", "TS"),
    ]


def main():
    orders = sample_orders()
    rules = [
        amount_positive,
        valid_pincode,
        stock_available,
        coupon_not_expired,
        payment_mode_allowed,
    ]
    combined_rule = and_(*rules)
    accepted = list(filter(combined_rule, orders))

    print("ORDER VALIDATION RULES")
    print("\n1) Validation of 10 orders:")
    for order in orders:
        failed = [rule.__name__ for rule in rules if not rule(order)]
        print(f"   {order.order_id}: {'VALID' if not failed else 'INVALID'}"
              + (f" | failed: {', '.join(failed)}" if failed else ""))
    print("   Accepted orders:", [order.order_id for order in accepted])

    print("\n2) and_, or_ and not_ helper demonstrations:")
    high_value = lambda order: order.amount >= 3000
    tn_order = lambda order: order.tax_state == "TN"
    print("   Valid AND high-value:",
          [o.order_id for o in filter(and_(combined_rule, high_value), orders)])
    print("   TN OR high-value:",
          [o.order_id for o in filter(or_(tn_order, high_value), orders)])
    print("   NOT stock available:",
          [o.order_id for o in filter(not_(stock_available), orders)])

    amounts = list(map(lambda order: order.amount, accepted))
    total_payable = reduce(lambda total, amount: total + amount, amounts, 0.0)
    highest_order = reduce(lambda best, amount: max(best, amount), amounts, 0.0)
    print("\n3) map() and functools.reduce():")
    print(f"   Accepted order amounts: {amounts}")
    print(f"   Total payable: Rs. {total_payable:,.2f}")
    print(f"   Highest accepted order value: Rs. {highest_order:,.2f}")

    print("\n4) State-specific tax calculators (5% TN, 8% KA, 6% MH):")
    tax_calculators = {
        "TN": make_tax_calculator(0.05),
        "KA": make_tax_calculator(0.08),
        "MH": make_tax_calculator(0.06),
    }
    for order in accepted:
        calculator = tax_calculators.get(order.tax_state, make_tax_calculator(0.05))
        print(f"   {order.order_id} ({order.tax_state}): tax = Rs. "
              f"{calculator(order):,.2f}")

    print("\n5) None handling:")
    found = find_order_by_id(orders, "O104")
    missing = find_order_by_id(orders, "O999")
    print("   Before guard: a missing lookup can return None.")
    print("   After guard: found order:", found.order_id if found is not None else "not found")
    print("   After guard: missing order:", missing.order_id if missing is not None else "not found")
    result = find_order_result(orders, "O999")
    if result.is_success:
        print("   Result wrapper:", result.value.order_id)
    else:
        print("   Result wrapper error:", result.error)

    if (matched := find_order_by_id(orders, "O108")) is not None:
        print("   Walrus lookup:", matched.order_id, matched.customer)
    else:
        print("   Walrus lookup: order not found")


if __name__ == "__main__":
    main()
