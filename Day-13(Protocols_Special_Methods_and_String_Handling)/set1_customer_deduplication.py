
from dataclasses import dataclass
from typing import NamedTuple, Protocol, runtime_checkable
import sys


def validate_email(email: str) -> bool:
    if not isinstance(email, str):
        return False
    cleaned = email.strip().casefold()
    return cleaned.count("@") == 1 and "." in cleaned.rsplit("@", 1)[-1]


class Customer:

    def __init__(self, name: str, email: str, phone: str):
        self.name = clean_name(name)
        self.email = email.strip().casefold()
        self.phone = phone.strip()
        if not self.name:
            raise ValueError("Customer name cannot be empty.")
        if not validate_email(self.email):
            raise ValueError(f"Invalid email: {email}")

    def __eq__(self, other):
        if not isinstance(other, Customer):
            return NotImplemented
        return self.email == other.email

    def __hash__(self):
        return hash(self.email)

    def __repr__(self):
        return (
            f"Customer(name={self.name!r}, email={self.email!r}, "
            f"phone={mask_phone(self.phone)!r})"
        )

    def __str__(self):
        return f"{self.name} <{self.email}> | Phone: {mask_phone(self.phone)}"


def clean_name(full_name: str) -> str:
    return " ".join(part.capitalize() for part in full_name.strip().split())


def mask_phone(phone: str) -> str:
    digits = "".join(character for character in phone if character.isdigit())
    if len(digits) <= 4:
        return "*" * len(digits)
    return "*" * (len(digits) - 4) + digits[-4:]


@dataclass(frozen=True)
class CustomerData:

    name: str
    email: str
    phone: str

    def __post_init__(self):
        object.__setattr__(self, "name", clean_name(self.name))
        object.__setattr__(self, "email", self.email.strip().casefold())
        object.__setattr__(self, "phone", self.phone.strip())


class CustomerTuple(NamedTuple):

    name: str
    email: str
    phone: str


@runtime_checkable
class Notifier(Protocol):
    def send(self, recipient: str, message: str) -> str:
        ...


class EmailNotifier:
    def send(self, recipient: str, message: str) -> str:
        return f"EMAIL sent to {recipient}: {message}"


class SmsNotifier:
    def send(self, recipient: str, message: str) -> str:
        return f"SMS sent to {recipient}: {message}"




class CustomerFactory:
    @classmethod
    def from_csv_line(cls, line: str) -> Customer:
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 3:
            raise ValueError("CSV line must contain name,email,phone.")
        return Customer(*parts)

    @staticmethod
    def is_valid_email(email: str) -> bool:
        return validate_email(email)


def main():
    print("CUSTOMER MASTER DE-DUPLICATION")
    records = [
        Customer("  ASHA   KUMAR ", "ASHA@example.com", "+91 98765 43210"),
        Customer("Asha Kumar", "asha@EXAMPLE.com", "9876543210"),
        Customer("Ravi Das", "ravi@example.com", "+91 91234 56789"),
        Customer("Meena Roy", "meena@example.com", "9000012345"),
    ]

    unique_customers = set(records)
    print(f"\nInput records: {len(records)}")
    print(f"Unique customers: {len(unique_customers)}")
    print("Unique records:")
    for customer in sorted(unique_customers, key=lambda item: item.email):
        print(" ", customer)
        print("   repr:", repr(customer))

    first = records[0]
    duplicate = records[1]
    print("\nEquality/hash proof:")
    print("first == duplicate:", first == duplicate)
    print("hash(first) == hash(duplicate):", hash(first) == hash(duplicate))
    print("Set removes the duplicate because equal objects have equal hashes.")

    print("\nDataclass vs NamedTuple:")
    data = CustomerData("Asha Kumar", "asha@example.com", "9876543210")
    tuple_data = CustomerTuple("Asha Kumar", "asha@example.com", "9876543210")
    print("Frozen dataclass:", data, "| hash:", hash(data))
    print("NamedTuple:", tuple_data, "| hash:", hash(tuple_data))
    print("Both are immutable and hashable here; dataclass has named fields and "
          "supports defaults, while NamedTuple is also tuple-like and indexable.")
    print("Approximate shallow sizes (bytes):",
          sys.getsizeof(data), "and", sys.getsizeof(tuple_data))

    print("\nString handling:")
    raw = "   aShA     kUmAr   "
    print("Original:", repr(raw))
    print("strip + split + join + case normalise:", clean_name(raw))
    print("Masked phone:", mask_phone("+91 98765 43210"))

    original = "Customer"
    changed = original.replace("C", "c")
    print("String immutability:", original, "->", changed)
    interned_a = sys.intern("customer_master")
    interned_b = sys.intern("customer_" + "master")
    print("Interning with sys.intern():", interned_a is interned_b)

    print("\nProtocol-based notifications (no inheritance required):")
    notifiers: list[Notifier] = [EmailNotifier(), SmsNotifier()]
    for notifier in notifiers:
        print(notifier.send("asha@example.com", "Welcome to our CRM."))

    print("\nAlternative constructor and static validation:")
    created = CustomerFactory.from_csv_line(
        "Nila Shah,nila@example.com,9876500011"
    )
    print(created)
    print("Email valid:", CustomerFactory.is_valid_email("nila@example.com"))


if __name__ == "__main__":
    main()
