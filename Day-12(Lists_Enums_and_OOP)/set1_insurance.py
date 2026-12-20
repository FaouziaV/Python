from abc import ABC, abstractmethod
from enum import Enum


class PolicyStatus(Enum):
    DRAFT = "Draft"
    ACTIVE = "Active"
    LAPSED = "Lapsed"
    CANCELLED = "Cancelled"


class Policy(ABC):
    def __init__(self, policy_number: str, status: PolicyStatus):
        self.policy_number = policy_number
        self.status = status

    @property
    def policy_number(self):
        return self._policy_number

    @policy_number.setter
    def policy_number(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Policy number cannot be empty.")
        self._policy_number = value.strip()

    @abstractmethod
    def calculate_premium(self) -> float:
        pass


class MotorPolicy(Policy):
    def __init__(self, policy_number, status, vehicle_value, risk_factor=0.04):
        super().__init__(policy_number, status)
        self.vehicle_value = vehicle_value
        self.risk_factor = risk_factor

    def calculate_premium(self):
        return self.vehicle_value * self.risk_factor


class HealthPolicy(Policy):
    def __init__(self, policy_number, status, age, base_premium=5000):
        super().__init__(policy_number, status)
        self.age = age
        self.base_premium = base_premium

    def calculate_premium(self):
        age_loading = max(0, self.age - 30) * 100
        return self.base_premium + age_loading


class TravelPolicy(Policy):
    def __init__(self, policy_number, status, travel_days, daily_rate=250):
        super().__init__(policy_number, status)
        self.travel_days = travel_days
        self.daily_rate = daily_rate

    def calculate_premium(self):
        return self.travel_days * self.daily_rate


def print_policy_report(policies):
    print("INSURANCE POLICY REPORT")
    print("-" * 45)
    for policy in policies:  
        print(
            f"{policy.policy_number:<12} "
            f"{policy.status.value:<10} "
            f"Premium: Rs. {policy.calculate_premium():,.2f}"
        )


def monthly_collection_by_region():
    collections = [
        [12000, 15000, 14000],  
        [18000, 17000, 19000], 
        [9000, 11000, 10000],  
    ]
    regions = ["North", "South", "East"]
    months = ["Jan", "Feb", "Mar"]

    print("\nMONTHLY COLLECTION")
    for region, row in zip(regions, collections):
        print(f"{region}: {row} | Total: Rs. {sum(row):,.2f}")

    column_totals = [
        sum(row[column] for row in collections)
        for column in range(len(months))
    ]
    print("Column totals:")
    for month, total in zip(months, column_totals):
        print(f"{month}: Rs. {total:,.2f}")


class HomePolicy(Policy):
    """New policy class added without changing the existing policy classes."""

    def __init__(self, policy_number, status, property_value, rate=0.002):
        super().__init__(policy_number, status)
        self.property_value = property_value
        self.rate = rate

    def calculate_premium(self):
        return self.property_value * self.rate


if __name__ == "__main__":
    policies = [
        MotorPolicy("MOT-101", PolicyStatus.ACTIVE, 600000),
        HealthPolicy("HLT-102", PolicyStatus.ACTIVE, 42),
        TravelPolicy("TRV-103", PolicyStatus.DRAFT, 12),
        MotorPolicy("MOT-104", PolicyStatus.LAPSED, 450000, 0.035),
        HealthPolicy("HLT-105", PolicyStatus.CANCELLED, 25),
        TravelPolicy("TRV-106", PolicyStatus.ACTIVE, 20, 300),
        MotorPolicy("MOT-107", PolicyStatus.ACTIVE, 800000, 0.045),
        HealthPolicy("HLT-108", PolicyStatus.DRAFT, 55, 6000),
        HomePolicy("HOM-109", PolicyStatus.ACTIVE, 3000000),
    ]
    print_policy_report(policies)
    monthly_collection_by_region()
