"""Unit tests for IEEE-754 significant-digit/bit rounding."""

import pytest

from core.rounding import RoundingResult, round_value


def test_decimal_ties() -> None:
    """Verify decimal rounding with halfway ties."""
    assert round_value("1.55", "decimal", 2) == RoundingResult("1.5", "1.6", "1.5", "1.6")
    assert round_value("-1.55", "decimal", 2) == RoundingResult("-1.5", "-1.5", "-1.6", "-1.6")
    assert round_value("1.45", "decimal", 2) == RoundingResult("1.4", "1.5", "1.4", "1.4")


def test_decimal_sub_one_values() -> None:
    """Verify -0.7783 rounded to 4, 3, and 2 significant digits."""
    assert round_value("-0.7783", "decimal", 4) == RoundingResult("-0.7783", "-0.7783", "-0.7783", "-0.7783")
    assert round_value("-0.7783", "decimal", 3) == RoundingResult("-0.778", "-0.778", "-0.779", "-0.778")
    assert round_value("-0.7783", "decimal", 2) == RoundingResult("-0.77", "-0.77", "-0.78", "-0.78")


def test_binary_seven_bits() -> None:
    """Verify 7-bit binary rounding."""
    assert round_value("+0.100101110", "binary", 7) == RoundingResult(
        "0.1001011", "0.1001100", "0.1001011", "0.1001100"
    )
    assert round_value("+0.100101010", "binary", 7) == RoundingResult(
        "0.1001010", "0.1001011", "0.1001010", "0.1001010"
    )
    assert round_value("+0.100101100", "binary", 7) == RoundingResult(
        "0.1001011", "0.1001011", "0.1001011", "0.1001011"
    )


def test_integer_and_padding() -> None:
    """Verify integer rounding and trailing-zero padding."""
    assert round_value("1234", "decimal", 2) == RoundingResult("1200", "1300", "1200", "1200")
    assert round_value("1.5", "decimal", 3) == RoundingResult("1.50", "1.50", "1.50", "1.50")
    assert round_value("0.00", "decimal", 2) == RoundingResult("0", "0", "0", "0")


def test_invalid_inputs() -> None:
    """Verify invalid inputs raise ValueError."""
    with pytest.raises(ValueError):
        round_value("1.55", "decimal", 0)
    with pytest.raises(ValueError):
        round_value("1.2", "binary", 2)
    with pytest.raises(ValueError):
        round_value("", "decimal", 2)
