from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")   # 3% of the amount
MIN_FEE = Decimal("2.00")    # minimum fee in USD
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    """Return the transfer fee in USD: 3% of amount, minimum 2.00, rounded to cents."""
    try:
        amount = Decimal(str(amount))
    except InvalidOperation:
        raise ValueError("amount must be a number")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be a positive number")

    fee = max(amount * FEE_RATE, MIN_FEE)
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)