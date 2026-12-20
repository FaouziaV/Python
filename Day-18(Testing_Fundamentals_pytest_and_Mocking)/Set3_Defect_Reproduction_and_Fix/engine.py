MAX_DISCOUNT_RATE = 0.30
CAMPAIGN_STATE = {"max_discount_rate": MAX_DISCOUNT_RATE}


class InvalidOrderError(ValueError):
    pass


def calculate_total(subtotal, coupon_rate=0.0, loyalty_rate=0.0):
    if subtotal < 0:
        raise InvalidOrderError("Subtotal cannot be negative")
    if not 0 <= coupon_rate <= 1 or not 0 <= loyalty_rate <= 1:
        raise InvalidOrderError("Discount rates must be between 0 and 1")
    combined_rate = 1 - (1 - coupon_rate) * (1 - loyalty_rate)
    applied_rate = min(combined_rate, CAMPAIGN_STATE["max_discount_rate"])
    return round(subtotal * (1 - applied_rate), 2)


def legacy_buggy_total(subtotal, coupon_rate=0.0, loyalty_rate=0.0):
    """Original defective implementation retained only to reproduce the incident."""
    coupon_discount = subtotal * coupon_rate
    loyalty_discount = subtotal * loyalty_rate
    total = subtotal - coupon_discount - loyalty_discount
    if coupon_rate and loyalty_rate:
        total -= coupon_discount  
    return round(total, 2)
