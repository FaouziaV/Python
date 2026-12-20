import pytest
from engine import (
    calculate_total, legacy_buggy_total, InvalidOrderError, CAMPAIGN_STATE, MAX_DISCOUNT_RATE
)


@pytest.fixture(autouse=True)
def reset_campaign_state():
    CAMPAIGN_STATE["max_discount_rate"] = MAX_DISCOUNT_RATE
    yield
    CAMPAIGN_STATE["max_discount_rate"] = MAX_DISCOUNT_RATE


@pytest.mark.smoke
def test_coupon_and_loyalty_are_each_applied_once():
    assert calculate_total(1000, 0.10, 0.05) == 855.00


@pytest.mark.parametrize("subtotal,coupon,loyalty,expected", [
    (1000, 0, 0, 1000),
    (1000, 0.10, 0, 900),
    (1000, 0, 0.10, 900),
    (1000, 0.20, 0.20, 700),
    (0, 0.10, 0.10, 0),
    (99.99, 0.05, 0.05, 90.24),
])
def test_discount_boundaries(subtotal, coupon, loyalty, expected):
    assert calculate_total(subtotal, coupon, loyalty) == expected


@pytest.mark.parametrize("subtotal,coupon,loyalty", [
    (-1, 0.1, 0), (100, -0.1, 0), (100, 0, 1.1), (100, 1.2, 0)
])
def test_invalid_values_raise(subtotal, coupon, loyalty):
    with pytest.raises(InvalidOrderError):
        calculate_total(subtotal, coupon, loyalty)


@pytest.mark.regression
def test_regression_coupon_and_loyalty_combination():
    assert calculate_total(1000, 0.10, 0.05) == 855.00


def test_original_defect_is_reproduced():
    assert legacy_buggy_total(1000, 0.10, 0.05) == 750.00
    assert legacy_buggy_total(1000, 0.10, 0.05) != 855.00



def test_campaign_state_is_reset_between_tests():
    CAMPAIGN_STATE["max_discount_rate"] = 0.20
    assert calculate_total(1000, 0.20, 0.20) == 800.00
