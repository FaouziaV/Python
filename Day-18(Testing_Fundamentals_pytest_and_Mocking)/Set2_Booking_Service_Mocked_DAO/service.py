from datetime import datetime, time


class BookingError(Exception):
    pass


class SeatUnavailable(BookingError):
    pass


class PaymentFailed(BookingError):
    pass


class DatabaseFailure(BookingError):
    pass


def booking_window_open():
    """Bookings are accepted from 08:00 through 20:00 local application time."""
    current = datetime.now().time()
    return time(8, 0) <= current <= time(20, 0)


class BookingService:
    def __init__(self, booking_dao, payment_gateway):
        self.booking_dao = booking_dao
        self.payment_gateway = payment_gateway

    def create_booking(self, customer_id, trip_id, seat_no, amount):
        if not booking_window_open():
            raise BookingError("Booking window is closed")
        if amount <= 0:
            raise ValueError("Amount must be positive")
        try:
            if not self.booking_dao.is_seat_available(trip_id, seat_no):
                raise SeatUnavailable("Requested seat is unavailable")
            payment_id = self.payment_gateway.charge(customer_id, amount)
            if not payment_id:
                raise PaymentFailed("Payment was declined")
            booking = self.booking_dao.save(
                customer_id=customer_id,
                trip_id=trip_id,
                seat_no=seat_no,
                payment_id=payment_id,
                amount=amount,
            )
            return booking
        except (SeatUnavailable, PaymentFailed, ValueError):
            raise
        except Exception as exc:
            raise DatabaseFailure("Booking persistence failed") from exc
