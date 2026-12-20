from datetime import datetime
from unittest.mock import Mock, MagicMock, patch
import pytest

from service import (
    BookingService, BookingError, SeatUnavailable, PaymentFailed, DatabaseFailure
)


@pytest.fixture
def dependencies():
    dao = Mock()
    gateway = MagicMock()
    dao.is_seat_available.return_value = True
    gateway.charge.return_value = "PAY-501"
    dao.save.return_value = {"booking_id": 101, "status": "CONFIRMED"}
    return dao, gateway, BookingService(dao, gateway)


@pytest.fixture
def open_booking_window():
    fake_datetime = Mock()
    fake_datetime.now.return_value = datetime(2026, 12, 20, 10, 30)
    with patch("service.datetime", fake_datetime):
        yield


@pytest.mark.smoke
def test_booking_success_and_interactions(dependencies, open_booking_window):
    dao, gateway, service = dependencies
    result = service.create_booking("C1", "TR1", "A1", 2500)
    assert result["status"] == "CONFIRMED"
    dao.is_seat_available.assert_called_once_with("TR1", "A1")
    gateway.charge.assert_called_once_with("C1", 2500)
    dao.save.assert_called_once()


def test_seat_unavailable_does_not_charge(dependencies, open_booking_window):
    dao, gateway, service = dependencies
    dao.is_seat_available.return_value = False
    with pytest.raises(SeatUnavailable):
        service.create_booking("C1", "TR1", "A1", 2500)
    gateway.charge.assert_not_called()
    dao.save.assert_not_called()


def test_payment_failure_does_not_save(dependencies, open_booking_window):
    dao, gateway, service = dependencies
    gateway.charge.side_effect = RuntimeError("gateway offline")
    with pytest.raises(DatabaseFailure):
        service.create_booking("C1", "TR1", "A1", 2500)
    dao.save.assert_not_called()


def test_declined_payment(dependencies, open_booking_window):
    dao, gateway, service = dependencies
    gateway.charge.return_value = None
    with pytest.raises(PaymentFailed):
        service.create_booking("C1", "TR1", "A1", 2500)
    dao.save.assert_not_called()


def test_database_failure_is_wrapped(dependencies, open_booking_window):
    dao, gateway, service = dependencies
    dao.save.side_effect = OSError("database unavailable")
    with pytest.raises(DatabaseFailure):
        service.create_booking("C1", "TR1", "A1", 2500)


@pytest.mark.parametrize("amount", [0, -1, -500])
def test_invalid_amount(dependencies, open_booking_window, amount):
    dao, gateway, service = dependencies
    with pytest.raises(ValueError):
        service.create_booking("C1", "TR1", "A1", amount)
    dao.is_seat_available.assert_not_called()
    gateway.charge.assert_not_called()


def test_booking_closed_by_time_patch(dependencies):
    dao, gateway, service = dependencies
    fake_datetime = Mock()
    fake_datetime.now.return_value = datetime(2026, 12, 20, 22, 0)
    with patch("service.datetime", fake_datetime):
        with pytest.raises(BookingError, match="closed"):
            service.create_booking("C1", "TR1", "A1", 2500)
    dao.is_seat_available.assert_not_called()



@pytest.mark.parametrize("available", [True, False])
def test_seat_availability_parameterized(dependencies, open_booking_window, available):
    dao, gateway, service = dependencies
    dao.is_seat_available.return_value = available
    if available:
        assert service.create_booking("C1", "TR1", "B2", 1500)["status"] == "CONFIRMED"
        gateway.charge.assert_called_once()
    else:
        with pytest.raises(SeatUnavailable):
            service.create_booking("C1", "TR1", "B2", 1500)
        gateway.charge.assert_not_called()
