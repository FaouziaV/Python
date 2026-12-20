from abc import ABC, abstractmethod
from enum import Enum


class VehicleType(Enum):
    CAR = "Car"
    BIKE = "Bike"
    VAN = "Van"


class Vehicle(ABC):
    def __init__(self, registration_number, mileage):
        self.registration_number = registration_number
        self.mileage = mileage

    @property
    def registration_number(self):
        return self._registration_number

    @registration_number.setter
    def registration_number(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Registration number cannot be empty.")
        self._registration_number = value.strip().upper()

    @property
    def mileage(self):
        return self._mileage

    @mileage.setter
    def mileage(self, value):
        if value < 0:
            raise ValueError("Mileage cannot be negative.")
        self._mileage = float(value)

    @property
    @abstractmethod
    def vehicle_type(self):
        pass

    @abstractmethod
    def daily_rate(self):
        pass

    @abstractmethod
    def late_fee(self, late_days):
        pass


class Car(Vehicle):
    vehicle_type = VehicleType.CAR

    def daily_rate(self):
        return 2500

    def late_fee(self, late_days):
        return max(0, late_days) * 500


class Bike(Vehicle):
    vehicle_type = VehicleType.BIKE

    def daily_rate(self):
        return 700

    def late_fee(self, late_days):
        return max(0, late_days) * 150


class Van(Vehicle):
    vehicle_type = VehicleType.VAN

    def daily_rate(self):
        return 3500

    def late_fee(self, late_days):
        return max(0, late_days) * 700


class Customer:
    def __init__(self, customer_id, name):
        if not str(customer_id).strip() or not name.strip():
            raise ValueError("Customer ID and name are required.")
        self.customer_id = str(customer_id)
        self.name = name


class Rental:
    """A Rental HAS-A Vehicle and HAS-A Customer (composition)."""

    def __init__(self, vehicle, customer, days, late_days=0):
        if days <= 0 or late_days < 0:
            raise ValueError("Rental days must be positive; late days cannot be negative.")
        self.vehicle = vehicle
        self.customer = customer
        self.days = days
        self.late_days = late_days

    def total_amount(self):
        return self.vehicle.daily_rate() * self.days + self.vehicle.late_fee(self.late_days)


class RentalService:
    def __init__(self):
        self.rentals = []

    def add_rental(self, rental):
        self.rentals.append(rental)

    def total_revenue(self):
        return sum(rental.total_amount() for rental in self.rentals)


class BillingService:
    def create_bill(self, rental):
        return (
            f"Customer: {rental.customer.name}\n"
            f"Vehicle: {rental.vehicle.vehicle_type.value}\n"
            f"Registration: {rental.vehicle.registration_number}\n"
            f"Amount: Rs. {rental.total_amount():,.2f}"
        )


class ReportPrinter:
    def print_bill(self, bill_text):
        print(bill_text)


if __name__ == "__main__":
    customer1 = Customer("C101", "Anu")
    customer2 = Customer("C102", "Rahul")

    rental_service = RentalService()
    rentals = [
        Rental(Car("TN 38 AB 1234", 18), customer1, days=3, late_days=1),
        Rental(Bike("TN 37 XY 7788", 45), customer2, days=2),
        Rental(Van("TN 39 CD 5555", 12), customer1, days=4, late_days=2),
    ]

    billing = BillingService()
    printer = ReportPrinter()

    for rental in rentals:
        rental_service.add_rental(rental)
        print("=" * 35)
        printer.print_bill(billing.create_bill(rental))

    print("=" * 35)
    print(f"Total revenue: Rs. {rental_service.total_revenue():,.2f}")
