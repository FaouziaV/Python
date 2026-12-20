from __future__ import annotations
import csv
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TextIO


class PaymentError(Exception):
    """Base class for payment-ingestion errors."""


class ValidationError(PaymentError):
    """A row has invalid business data."""


class ReconciliationError(PaymentError):
    """A row cannot be reconciled with expected payment information."""


class InvalidAmountError(ValidationError):
    """Payment amount is missing, malformed or not positive."""


class AuditLog:
    """Context manager that guarantees the audit log is closed."""
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.file: TextIO | None = None

    def __enter__(self):
        self.file = self.path.open("w", encoding="utf-8")
        self.file.write("PAYMENT INGESTION AUDIT\\n")
        return self

    def write(self, message: str):
        if self.file is None or self.file.closed:
            raise RuntimeError("Audit log is not open")
        self.file.write(message + "\\n")
        self.file.flush()

    def __exit__(self, exc_type, exc_value, traceback):
        if self.file and not self.file.closed:
            self.file.write("AUDIT CLOSED\\n")
            self.file.close()
        return False 


def parse_amount(raw: str, row_number: int) -> Decimal:
    if raw is None or not str(raw).strip():
        raise InvalidAmountError(f"row {row_number}: amount is missing")
    try:
        amount = Decimal(str(raw).strip())
    except InvalidOperation as exc:
        raise InvalidAmountError(
            f"row {row_number}: amount {raw!r} is not numeric"
        ) from exc
    if amount <= 0:
        raise InvalidAmountError(f"row {row_number}: amount must be positive")
    return amount


def ingest(csv_path: str | Path, audit_path: str | Path, error_path: str | Path):
    failures = []
    successful = []
    error_counts = Counter()
    revenue_by_mode = defaultdict(Decimal)

    with AuditLog(audit_path) as audit:
        with Path(csv_path).open(newline="", encoding="utf-8") as source:
            reader = csv.DictReader(source)
            for row_number, row in enumerate(reader, start=2):
                try:
                    payment_id = row["payment_id"].strip()
                    customer_id = row["customer_id"].strip()
                    amount = parse_amount(row.get("amount"), row_number)
                    mode = row["payment_mode"].strip().upper()
                    status = row["status"].strip().upper()

                    if not payment_id or not customer_id:
                        raise ValidationError(f"row {row_number}: missing identifier")
                    if mode not in {"UPI", "CARD", "CASH", "NETBANKING"}:
                        raise ReconciliationError(
                            f"row {row_number}: unsupported payment mode {mode!r}"
                        )
                    if status != "SUCCESS":
                        raise ReconciliationError(
                            f"row {row_number}: payment status is {status}"
                        )

                    record = {
                        "payment_id": payment_id,
                        "customer_id": customer_id,
                        "amount": amount,
                        "payment_mode": mode,
                        "status": status,
                    }
                    successful.append(record)
                    revenue_by_mode[mode] += amount
                    audit.write(f"ACCEPT {payment_id} {amount} {mode}")
                except (InvalidAmountError, ValidationError, ReconciliationError,
                        KeyError, ValueError) as exc:
                    error_type = type(exc).__name__
                    error_counts[error_type] += 1
                    failures.append({
                        "row_number": row_number,
                        "payment_id": row.get("payment_id", ""),
                        "error_type": error_type,
                        "message": str(exc),
                    })
                    audit.write(f"REJECT row={row_number} type={error_type}: {exc}")

    with Path(error_path).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["row_number", "payment_id", "error_type", "message"]
        )
        writer.writeheader()
        writer.writerows(failures)

    return successful, failures, error_counts, revenue_by_mode


def demonstrate_exception_chaining():
    try:
        parse_amount("ten rupees", 999)
    except InvalidAmountError as exc:
        print("   Custom InvalidAmountError:", exc)
        print("   Original cause:", type(exc.__cause__).__name__)


def main():
    root = Path(__file__).resolve().parent
    successful, failures, counts, revenue = ingest(
        root / "data" / "payments.csv",
        root / "payment_audit.log",
        root / "payment_errors.csv",
    )
    print("PAYMENT FILE INGESTION")
    print(f"Input rows: 200 | successful: {len(successful)} | failed: {len(failures)}")
    print("\nFailure summary by exception type:")
    for error_type, count in counts.most_common():
        print(f"   {error_type:<22} {count}")
    print("\nTotal successful amount per payment mode:")
    for mode in sorted(revenue):
        print(f"   {mode:<12} Rs. {revenue[mode]:,.2f}")
    print("\nException hierarchy: PaymentError -> ValidationError / ReconciliationError")
    print("InvalidAmountError is a specialised ValidationError.")
    demonstrate_exception_chaining()
    print("\nContext manager: payment_audit.log is closed automatically, even on errors.")
    print("Generated: payment_errors.csv and payment_audit.log")


if __name__ == "__main__":
    main()
