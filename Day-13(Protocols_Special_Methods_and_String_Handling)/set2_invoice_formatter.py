from dataclasses import dataclass
from typing import Final, Protocol
from time import perf_counter
from io import StringIO


TAX_RATE: Final[float] = 0.18

@dataclass
class InvoiceLine:
    description: str
    quantity: int
    unit_price: float

    @property
    def amount(self) -> float:
        return self.quantity * self.unit_price

    def __str__(self) -> str:
        return f"{self.description} x {self.quantity}"

    def __repr__(self) -> str:
        return (
            f"InvoiceLine(description={self.description!r}, "
            f"quantity={self.quantity!r}, unit_price={self.unit_price!r})"
        )


class Invoice:
    def __init__(self, invoice_number: str, customer: str,
                 lines: list[InvoiceLine]):
        self.invoice_number = invoice_number
        self.customer = customer
        self.lines = lines

    @property
    def subtotal(self) -> float:
        return sum(line.amount for line in self.lines)

    @property
    def tax(self) -> float:
        return self.subtotal * TAX_RATE

    @property
    def total(self) -> float:
        return self.subtotal + self.tax

    def __str__(self) -> str:
        return f"Invoice {self.invoice_number} for {self.customer}"

    def __repr__(self) -> str:
        return (
            f"Invoice(invoice_number={self.invoice_number!r}, "
            f"customer={self.customer!r}, lines={self.lines!r})"
        )

    def format_invoice(self) -> str:
        template = """
============================================================
                    SALES INVOICE
============================================================
Invoice No : {number}
Customer   : {customer}
------------------------------------------------------------
{line_header}
{line_rows}
------------------------------------------------------------
{subtotal_label:<38} ₹{subtotal:>12,.2f}
{tax_label:<38} ₹{tax:>12,.2f}
{total_label:<38} ₹{total:>12,.2f}
============================================================
""".strip("\n")
        rows = []
        for line in self.lines:
            rows.append(
                f"{line.description:<25.25} "
                f"{line.quantity:>5} "
                f"₹{line.unit_price:>10,.2f} "
                f"₹{line.amount:>12,.2f}"
            )
        return template.format(
            number=self.invoice_number,
            customer=self.customer,
            line_header=f"{'Item':<25} {'Qty':>5} {'Unit price':>12} {'Amount':>13}",
            line_rows="\n".join(rows),
            subtotal_label='Subtotal',
            tax_label='Tax (18%)',
            total_label='TOTAL',
            subtotal=self.subtotal,
            tax=self.tax,
            total=self.total,
        )


class Printable(Protocol):
    def to_text(self) -> str:
        ...


class InvoiceText:

    def __init__(self, text: str):
        self.text = text

    def to_text(self) -> str:
        return self.text


class ShippingLabel:

    def __init__(self, recipient: str, address: str):
        self.recipient = recipient
        self.address = address

    def to_text(self) -> str:
        return f"SHIP TO: {self.recipient}\n{self.address}"


def build_with_plus(items: list[str]) -> str:
    result = ""
    for item in items:
        result += item + "\n"
    return result


def build_with_join(items: list[str]) -> str:
    return "\n".join(items)


def build_with_stringio(items: list[str]) -> str:
    output = StringIO()
    for item in items:
        output.write(item)
        output.write("\n")
    return output.getvalue()


def benchmark_builders(count: int = 1000, repeats: int = 100) -> list[tuple[str, float]]:
    items = [f"Item {index:04d} - sample invoice line" for index in range(count)]
    builders = [
        ("+= concatenation", build_with_plus),
        ("join()", build_with_join),
        ("io.StringIO()", build_with_stringio),
    ]
    results = []
    for name, builder in builders:
        start = perf_counter()
        for _ in range(repeats):
            builder(items)
        elapsed = perf_counter() - start
        results.append((name, elapsed))
    return results


def main():
    lines = [
        InvoiceLine("Laptop", 2, 55000.00),
        InvoiceLine("Wireless Mouse", 3, 750.00),
        InvoiceLine("USB-C Adapter", 1, 1250.00),
    ]
    invoice = Invoice("INV-2026-001", "Asha Kumar", lines)

    print(invoice.format_invoice())
    print("\nstr(invoice):", str(invoice))
    print("repr(invoice):", repr(invoice))
    print("str(first line):", str(lines[0]))
    print("repr(first line):", repr(lines[0]))

    print("\nProtocol demonstration:")
    printable_objects: list[Printable] = [
        InvoiceText(invoice.format_invoice()),
        ShippingLabel("Asha Kumar", "12 Lake Road, Coimbatore"),
    ]
    for item in printable_objects:
        print(item.to_text().splitlines()[0])

    print("\nTiming 1,000 invoice lines (100 repetitions):")
    print(f"{'Method':<22} {'Elapsed seconds':>18}")
    print("-" * 42)
    for method, seconds in benchmark_builders():
        print(f"{method:<22} {seconds:>18.6f}")
    print("Timing varies by computer and Python version; compare the values "
          "printed on your machine.")


if __name__ == "__main__":
    main()
