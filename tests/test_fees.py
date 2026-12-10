from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize("amount, expected", [
    ("10.00", "2.00"),      # brief: minimum fee applies
    ("50.00", "2.00"),      # brief: minimum fee applies
    ("66.67", "2.00"),      # brief: 3% = 2.0001, rounds to 2.00
    ("100.00", "3.00"),     # brief: plain 3%
    ("1000.00", "30.00"),   # brief: maximum amount
])
def test_brief_examples(amount, expected):
    assert calculate_fee(amount) == Decimal(expected)


@pytest.mark.parametrize("amount, expected", [
    ("66.66", "2.00"),      # 3% = 1.9998, below minimum
    ("70.00", "2.10"),      # just above the minimum threshold
    ("75.00", "2.25"),
    ("101.50", "3.05"),     # 3.045 must round half UP (banker's rounding gives 3.04)
])
def test_boundaries_and_rounding(amount, expected):
    assert calculate_fee(amount) == Decimal(expected)


def test_returns_decimal_with_two_places():
    fee = calculate_fee("100")
    assert isinstance(fee, Decimal)
    assert fee == Decimal("3.00")
    assert str(fee) == "3.00"


def test_accepts_int_and_float_inputs():
    assert calculate_fee(100) == Decimal("3.00")
    assert calculate_fee(66.67) == Decimal("2.00")


@pytest.mark.parametrize("bad", [0, -5, "abc", "NaN", "Infinity", None])
def test_invalid_amounts_raise(bad):
    with pytest.raises(ValueError):
        calculate_fee(bad)