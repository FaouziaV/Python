from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from heapq import heappush, heappop
from operator import attrgetter


@dataclass(frozen=True)
class Ticket:
    ticket_no: str
    user: str
    summary: str
    priority: int
    created_at: datetime
    category: str
    resolved: bool = False


def deduplicate_tickets(tickets):
    earliest = {}
    for ticket in sorted(tickets, key=attrgetter("created_at", "ticket_no")):
        key = (ticket.user.casefold().strip(), " ".join(ticket.summary.casefold().split()))
        earliest.setdefault(key, ticket)
    return list(earliest.values())


def ticket_sort_key(ticket):
    return (-ticket.priority, ticket.created_at, ticket.ticket_no)


def build_priority_heap(tickets):
    heap = []
    for ticket in tickets:
        heappush(heap, (-ticket.priority, ticket.created_at, ticket.ticket_no, ticket))
    return heap


def category_and_user_report(tickets):
    categories = Counter(ticket.category for ticket in tickets)
    by_user = defaultdict(int)
    for ticket in tickets:
        by_user[ticket.user] += 1
    return categories, by_user


class UnresolvedTicketIterator:

    def __init__(self, tickets):
        self._tickets = [ticket for ticket in tickets if not ticket.resolved]
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._tickets):
            raise StopIteration
        ticket = self._tickets[self._index]
        self._index += 1
        return ticket


def sample_tickets():
    users = ["Asha", "Ravi", "Meena", "Kiran", "Nila", "Arun"]
    summaries = [
        "Login issue", "Payment failed", "Reset password", "App is slow",
        "Cannot upload file", "Account locked", "Email not received",
        "Refund request", "Profile update", "Network error",
    ]
    categories = ["Account", "Billing", "Technical", "Access", "General"]
    tickets = []
    start = datetime(2026, 12, 1, 9, 0)
    for i in range(30):
        user = users[(i * 3 + i // 4) % len(users)]
        summary = summaries[(i * 7 + i // 5) % len(summaries)]
        if i in (12, 23, 28):
            user, summary = users[0], "Login issue"
        tickets.append(Ticket(
            ticket_no=f"T{i + 1:03d}",
            user=user,
            summary=summary,
            priority=(i * 5) % 5 + 1,
            created_at=start + timedelta(minutes=(i * 13) % 240),
            category=categories[i % len(categories)],
            resolved=(i % 4 == 0),
        ))
    return tickets


def main():
    tickets = sample_tickets()
    print("SUPPORT TICKET QUEUE")
    print(f"Input tickets: {len(tickets)}")

    unique = deduplicate_tickets(tickets)
    print(f"\n1) De-duplication: {len(tickets) - len(unique)} duplicate(s) removed; "
          f"{len(unique)} ticket(s) retained.")
    for ticket in sorted(unique, key=attrgetter("ticket_no")):
        print(f"  {ticket.ticket_no} | {ticket.user:<6} | {ticket.summary}")

    ordered = sorted(unique, key=ticket_sort_key)
    print("\n2) Sorted tickets (priority DESC, time ASC, ticket number ASC):")
    for ticket in ordered:
        print(f"  P{ticket.priority} | {ticket.created_at:%H:%M} | "
              f"{ticket.ticket_no} | {ticket.user} | {ticket.summary}")

    heap = build_priority_heap(unique)
    print("\n3) Heap service order (first 10):")
    for _ in range(min(10, len(heap))):
        _, _, _, ticket = heappop(heap)
        print(f"  Serving {ticket.ticket_no}: priority {ticket.priority}, "
              f"{ticket.summary} ({ticket.user})")

    categories, by_user = category_and_user_report(unique)
    print("\n4) Tickets by category:", dict(sorted(categories.items())))
    print("   Tickets by user:", dict(sorted(by_user.items())))

    unresolved = list(UnresolvedTicketIterator(unique))
    print(f"\n5) Unresolved-ticket iterator: {len(unresolved)} unresolved ticket(s)")
    for ticket in unresolved:
        print(f"  {ticket.ticket_no} | P{ticket.priority} | {ticket.user}")


if __name__ == "__main__":
    main()
