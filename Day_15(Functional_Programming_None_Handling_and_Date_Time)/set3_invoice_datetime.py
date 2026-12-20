from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Optional
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Invoice:
    invoice_id: str
    customer: str
    invoice_date: date
    amount: float
    timezone_name: str


def due_date(invoice: Invoice) -> date:
    return invoice.invoice_date + timedelta(days=30)


def overdue_days(invoice: Invoice, as_of: date) -> int:
    return max(0, (as_of - due_date(invoice)).days)


def convert_invoice_datetime(local_dt: datetime, target_zone: str) -> datetime:
    if local_dt.tzinfo is None or local_dt.utcoffset() is None:
        raise ValueError("A timezone-aware datetime is required.")
    return local_dt.astimezone(ZoneInfo(target_zone))


def next_working_day(start: date, holidays: set[date]) -> date:
    candidate = start + timedelta(days=1)
    while candidate.weekday() >= 5 or candidate in holidays:
        candidate += timedelta(days=1)
    return candidate


def find_invoice_by_id(invoices: list[Invoice], invoice_id: str) -> Optional[Invoice]:
    for invoice in invoices:
        if invoice.invoice_id == invoice_id:
            return invoice
    return None


def overdue_sort_key(invoice: Invoice, as_of: date):
    return (-overdue_days(invoice, as_of), -invoice.amount, invoice.invoice_id)


def sample_invoices():
    return [
        Invoice("INV-101", "Asha", date(2026, 10, 1), 12500.00, "Asia/Kolkata"),
        Invoice("INV-102", "Ravi", date(2026, 11, 1), 48000.00, "America/New_York"),
        Invoice("INV-103", "Meena", date(2026, 11, 15), 22000.00, "UTC"),
        Invoice("INV-104", "Kiran", date(2026, 12, 1), 7600.00, "Asia/Kolkata"),
        Invoice("INV-105", "Nila", date(2026, 10, 20), 48000.00, "UTC"),
        Invoice("INV-106", "Arun", date(2026, 12, 5), 15900.00, "America/New_York"),
    ]


def main():
    invoices = sample_invoices()
    as_of = date(2026, 12, 20)
    print("INVOICE DUE-DATE AND TIME-ZONE CALCULATOR")
    print(f"As-of date: {as_of}")

    print("\n1) Due dates and overdue days (invoice date + 30 days):")
    for invoice in invoices:
        due = due_date(invoice)
        days = overdue_days(invoice, as_of)
        status = f"{days} day(s) overdue" if days else "not overdue"
        print(f"   {invoice.invoice_id} | due {due} | {status} | Rs. {invoice.amount:,.2f}")

    print("\n2) Time-zone conversion examples:")
    utc_dt = datetime(2026, 12, 20, 12, 0, tzinfo=ZoneInfo("UTC"))
    kolkata_dt = convert_invoice_datetime(utc_dt, "Asia/Kolkata")
    new_york_dt = convert_invoice_datetime(utc_dt, "America/New_York")
    print("   UTC:        ", utc_dt.isoformat())
    print("   Asia/Kolkata:", kolkata_dt.isoformat())
    print("   New York:    ", new_york_dt.isoformat())
    print("   Naive datetime:", "has no timezone/offset; it cannot safely identify an instant.")

    print("\n3) Next working day, skipping weekends and holidays:")
    holidays = {date(2026, 12, 25), date(2026, 12, 28)}
    start = date(2026, 12, 24)
    print(f"   Starting after {start}; holidays={sorted(holidays)}")
    print("   Next working day:", next_working_day(start, holidays))

    print("\n4) Optional[Invoice] lookup and guard clause:")
    found = find_invoice_by_id(invoices, "INV-103")
    missing = find_invoice_by_id(invoices, "INV-999")
    if found is None:
        print("   INV-103: not found")
    else:
        print(f"   INV-103: {found.customer}, Rs. {found.amount:,.2f}")
    if missing is None:
        print("   INV-999: not found (guard clause handled None)")
    else:
        print("   INV-999:", missing.customer)

    print("\n5) Overdue invoices sorted by days overdue DESC, amount DESC:")
    overdue = [invoice for invoice in invoices if overdue_days(invoice, as_of) > 0]
    for invoice in sorted(overdue, key=lambda item: overdue_sort_key(item, as_of)):
        print(f"   {invoice.invoice_id} | {overdue_days(invoice, as_of):>3} days | "
              f"Rs. {invoice.amount:>10,.2f} | {invoice.customer}")

    print("\nBoundary and time-zone test cases:")
    tests = []
    exact_due = Invoice("T1", "Exact", date(2026, 11, 20), 100, "UTC")
    tests.append(("Exactly due date", overdue_days(exact_due, date(2026, 12, 20)) == 0))
    one_late = Invoice("T2", "Late", date(2026, 11, 19), 100, "UTC")
    tests.append(("One day overdue", overdue_days(one_late, date(2026, 12, 20)) == 1))
    tests.append(("Weekend skipped", next_working_day(date(2026, 12, 25), set()) == date(2026, 12, 28)))
    tests.append(("Holiday skipped", next_working_day(date(2026, 12, 25), {date(2026, 12, 28)}) == date(2026, 12, 29)))
    converted = convert_invoice_datetime(utc_dt, "Asia/Kolkata")
    tests.append(("Timezone conversion preserves instant",
                  converted.astimezone(timezone.utc) == utc_dt))
    try:
        convert_invoice_datetime(datetime(2026, 12, 20, 12, 0), "Asia/Kolkata")
        naive_rejected = False
    except ValueError:
        naive_rejected = True
    tests.append(("Naive datetime rejected", naive_rejected))

    for label, passed in tests:
        print(f"   {'PASS' if passed else 'FAIL'} – {label}")
    assert all(passed for _, passed in tests)


if __name__ == "__main__":
    main()
