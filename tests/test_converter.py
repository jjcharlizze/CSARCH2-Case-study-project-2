"""Tests for core.converter"""
# Python's float() rounds correctly so it is used as the answer key in many tests

import random
import struct

import pytest

from core.converter import decimal_to_binary64


# hex that Python itself gives for the same text
def python_hex(text: str) -> str:
    return f"{struct.unpack('>Q', struct.pack('>d', float(text)))[0]:016X}"


def convert_hex(text: str) -> str:
    return decimal_to_binary64(text).hexadecimal


# --- normal numbers ---------------------------------------------------------
@pytest.mark.parametrize(
    "text,expected",
    [
        ("-12.375", "C028C00000000000"),
        ("1", "3FF0000000000000"),
        ("1.0", "3FF0000000000000"),
        ("+1.5", "3FF8000000000000"),
        ("2", "4000000000000000"),
        ("0.5", "3FE0000000000000"),
        ("0.1", "3FB999999999999A"),
        ("1.7976931348623157e308", "7FEFFFFFFFFFFFFF"),  # largest normal
        ("2.2250738585072014e-308", "0010000000000000"),  # smallest normal
    ],
)
def test_known_values(text: str, expected: str) -> None:
    assert convert_hex(text) == expected


def test_bit_fields_and_spacing() -> None:
    result = decimal_to_binary64("-12.375")
    assert result.sign_bit == "1"
    assert result.exponent_bits == "10000000010"
    assert result.mantissa_bits == "1000110000000000000000000000000000000000000000000000"
    assert result.binary_spaced == f"1 {result.exponent_bits} {result.mantissa_bits}"
    assert result.special_case is None


@pytest.mark.parametrize("text", ["1e5", "1E5", "1.5e-3", "-2.5E+10", ".5", "5.", "007", "  3.25  "])
def test_different_notations(text: str) -> None:
    assert convert_hex(text) == python_hex(text)


# --- special values ---------------------------------------------------------
@pytest.mark.parametrize(
    "text,expected,label",
    [
        ("0", "0000000000000000", "Positive zero"),
        ("-0", "8000000000000000", "Negative zero"),
        ("-0e10", "8000000000000000", "Negative zero"),
        ("inf", "7FF0000000000000", "Positive infinity"),
        ("+Infinity", "7FF0000000000000", "Positive infinity"),
        ("-inf", "FFF0000000000000", "Negative infinity"),
        ("-INFINITY", "FFF0000000000000", "Negative infinity"),
        ("nan", "7FF8000000000000", "NaN (Not a Number)"),
        ("NaN", "7FF8000000000000", "NaN (Not a Number)"),
    ],
)
def test_zero_infinity_and_nan(text: str, expected: str, label: str) -> None:
    result = decimal_to_binary64(text)
    assert result.hexadecimal == expected
    assert result.special_case == label


@pytest.mark.parametrize(
    "text,expected",
    [
        ("4.9406564584124654e-324", "0000000000000001"),  # smallest denormalized
        ("2.2250738585072009e-308", "000FFFFFFFFFFFFF"),  # largest denormalized
    ],
)
def test_denormalized(text: str, expected: str) -> None:
    result = decimal_to_binary64(text)
    assert result.hexadecimal == expected
    assert result.exponent_bits == "00000000000"
    assert "Denormalized" in result.special_case


@pytest.mark.parametrize(
    "text,expected,word",
    [
        ("1e309", "7FF0000000000000", "Overflow"),
        ("-1e400", "FFF0000000000000", "Overflow"),
        ("1e999999999", "7FF0000000000000", "Overflow"),
        ("1e-400", "0000000000000000", "Underflow"),
        ("-1e-400", "8000000000000000", "Underflow"),
        ("1e-999999999", "0000000000000000", "Underflow"),
    ],
)
def test_overflow_and_underflow(text: str, expected: str, word: str) -> None:
    result = decimal_to_binary64(text)
    assert result.hexadecimal == expected
    assert word in result.special_case


# --- rounding ---------------------------------------------------------------
@pytest.mark.parametrize(
    "text",
    [
        "9007199254740993",  # exact tie, stays on the even neighbour
        "9007199254740995",  # exact tie, rounds up to the even neighbour
        "2.2250738585072013e-308",  # rounds up into the smallest normal
        "1.7976931348623159e308",  # just past the largest double
        "1e-310",  # denormalized that needs rounding
    ],
)
def test_rounding_edge_cases(text: str) -> None:
    assert convert_hex(text) == python_hex(text)


def test_steps_explain_the_rounding() -> None:
    assert any("rounded up" in step for step in decimal_to_binary64("0.1").steps)
    assert any("tie" in step for step in decimal_to_binary64("9007199254740993").steps)


# --- invalid input ----------------------------------------------------------
@pytest.mark.parametrize(
    "text",
    ["", "   ", "abc", "1/3", "1_000", "1e", "--1", "+-1", "0x10", "1 000", "- 5", "1,5", "snan", "e5", "."],
)
def test_invalid_input(text: str) -> None:
    with pytest.raises(ValueError):
        decimal_to_binary64(text)


# --- random check against Python --------------------------------------------
def test_random_decimal_strings() -> None:
    rng = random.Random(754)
    for _ in range(3000):
        digits = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 30)))
        text = f"{rng.choice(['', '-'])}{digits}.{rng.randint(0, 999999)}e{rng.randint(-330, 310)}"
        assert convert_hex(text) == python_hex(text), text