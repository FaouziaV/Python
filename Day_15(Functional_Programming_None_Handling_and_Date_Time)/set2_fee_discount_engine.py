from functools import reduce
from typing import Callable


class DiscountRule:

    def __init__(self, name: str, rate: float, eligible: Callable[[dict], bool]):
        if not 0 <= rate <= 1:
            raise ValueError("Discount rate must be between 0 and 1.")
        self.name = name
        self.rate = rate
        self.eligible = eligible

    def __call__(self, amount: float, student: dict) -> float:
        if self.eligible(student):
            return amount * (1 - self.rate)
        return amount


def early_bird_eligible(student: dict) -> bool:
    return student["registered_days_before"] >= 30


def sibling_eligible(student: dict) -> bool:
    return student["siblings_enrolled"] >= 2


def scholarship_eligible(student: dict) -> bool:
    return student["scholarship"] is True


def calculate_fee_imperative(base_fee: float, student: dict, rules: list[DiscountRule]) -> float:
    amount = base_fee
    for rule in rules:
        amount = rule(amount, student)
    return amount


def calculate_fee_functional(base_fee: float, student: dict, rules: list[DiscountRule]) -> float:
    return reduce(lambda amount, rule: rule(amount, student), rules, base_fee)


def make_multiplier_functions_bad():
    return [lambda value: value * rate for rate in (0.05, 0.10, 0.15)]


def make_multiplier_functions_fixed():
    return [lambda value, rate=rate: value * rate for rate in (0.05, 0.10, 0.15)]


def main():
    rules = [
        DiscountRule("Early bird", 0.10, early_bird_eligible),
        DiscountRule("Sibling", 0.05, sibling_eligible),
        DiscountRule("Scholarship", 0.20, scholarship_eligible),
    ]
    students = [
        {"name": "Asha", "registered_days_before": 45,
         "siblings_enrolled": 2, "scholarship": True},
        {"name": "Ravi", "registered_days_before": 10,
         "siblings_enrolled": 1, "scholarship": False},
        {"name": "Meena", "registered_days_before": 35,
         "siblings_enrolled": 1, "scholarship": False},
    ]
    base_fee = 20000.0

    print("FEE AND DISCOUNT ENGINE")
    print("\n1) Callable DiscountRule objects:")
    for rule in rules:
        print(f"   {rule.name}: {rule.rate:.0%}")

    print("\n2) Discount chaining with reduce (early bird -> sibling -> scholarship):")
    for student in students:
        final_fee = calculate_fee_functional(base_fee, student, rules)
        print(f"   {student['name']:<8} base=Rs. {base_fee:,.2f} "
              f"final=Rs. {final_fee:,.2f}")

    print("\n3) Procedural loop versus functional refactor:")
    example = students[0]
    old_value = calculate_fee_imperative(base_fee, example, rules)
    new_value = calculate_fee_functional(base_fee, example, rules)
    print(f"   Original loop result: Rs. {old_value:,.2f}")
    print(f"   Refactored reduce result: Rs. {new_value:,.2f}")
    print("   Same behaviour:", old_value == new_value)
    eligible_names = [s["name"] for s in students if s["registered_days_before"] >= 30]
    doubled_fees = list(map(lambda fee: fee * 2, [1000, 1500, 2000]))
    print("   Eligible early-bird learners (comprehension):", eligible_names)
    print("   Doubled sample fees (map + lambda):", doubled_fees)

    print("\n4) Bound methods, constructor references and dispatch table:")
    names = ["vijay", "asha", "meena"]
    print("   sorted(..., key=str.casefold):", sorted(names, key=str.casefold))
    fees = ["1000", "2500", "500"]
    print("   map(float, fees):", list(map(float, fees)))
    print("   map(int, values):", list(map(int, ["2", "4", "6"])))
    dispatch = {
        "early": rules[0],
        "sibling": rules[1],
        "scholarship": rules[2],
    }
    print("   Dispatch table:", {
        key: f"Rs. {rule(base_fee, example):,.2f}"
        for key, rule in dispatch.items()
    })

    print("\n5) Closure late-binding problem and fix:")
    bad = make_multiplier_functions_bad()
    fixed = make_multiplier_functions_fixed()
    print("   Incorrect lambdas (all use final 15% rate):",
          [round(fn(100), 2) for fn in bad])
    print("   Fixed lambdas (5%, 10%, 15%):",
          [round(fn(100), 2) for fn in fixed])

    assert calculate_fee_imperative(base_fee, students[0], rules) == calculate_fee_functional(base_fee, students[0], rules)
    assert round(calculate_fee_functional(base_fee, students[0], rules), 2) == 13680.00
    assert [round(fn(100), 2) for fn in fixed] == [5.0, 10.0, 15.0]
    assert [round(fn(100), 2) for fn in bad] == [15.0, 15.0, 15.0]
    print("\nAssertions: all passed.")


if __name__ == "__main__":
    main()
