"""Tests for core.arithmetic (GRS addition and multiplication)."""

import math
import struct

import pytest

from core.arithmetic import perform_grs_arithmetic


def _float_to_hex(x: float) -> str:
    return f"{struct.unpack('>Q', struct.pack('>d', x))[0]:016X}"


def _hex_to_float(hex_str: str) -> float:
    return struct.unpack(">d", bytes.fromhex(hex_str))[0]


# --- Normal addition & multiplication (decimal & hex) -----------------------


@pytest.mark.parametrize(
    "a_str,b_str,expected_val",
    [
        ("1.5", "2.25", 3.75),
        ("1.5", "1.5", 3.0),  # carry-out normalization
        ("1.0", "-0.875", 0.125),  # effective subtraction
        ("-12.375", "4.125", -8.25),
        ("-3.5", "-2.25", -5.75),
        ("0.1", "0.2", 0.1 + 0.2),
        ("123457.1467", "-123456.659", 123457.1467 - 123456.659),
    ],
)
def test_decimal_addition(a_str: str, b_str: str, expected_val: float) -> None:
    res = perform_grs_arithmetic(a_str, b_str, "decimal", "addition")
    assert res.hexadecimal == _float_to_hex(expected_val)
    assert res.decimal == repr(expected_val)
    assert res.special_case is None
    assert any("Step 1:" in s for s in res.steps)
    assert any("Step 4:" in s for s in res.steps)


@pytest.mark.parametrize(
    "a_hex,b_hex",
    [
        ("3FF8000000000000", "4002000000000000"),  # 1.5 + 2.25
        ("0x3ff8000000000000", "0X4002000000000000"),  # 0x prefix & mixed case
        ("3FF0000000000000", "BFF0000000000000"),  # 1.0 + (-1.0)
        ("400921FB54442D18", "3FE0000000000000"),  # pi + 0.5
        ("0008000000000000", "0008000000000000"),  # denormal + denormal -> smallest normal
    ],
)
def test_hex_addition(a_hex: str, b_hex: str) -> None:
    res = perform_grs_arithmetic(a_hex, b_hex, "hex", "addition")
    expected = _hex_to_float(a_hex.lower().removeprefix("0x")) + _hex_to_float(
        b_hex.lower().removeprefix("0x")
    )
    assert res.hexadecimal == _float_to_hex(expected)


@pytest.mark.parametrize(
    "a_str,b_str,expected_val",
    [
        ("1.5", "2.25", 3.375),
        ("1.5", "-2.25", -3.375),
        ("-1.5", "-2.25", 3.375),
        ("0.1", "0.2", 0.1 * 0.2),
        ("1e20", "1e-10", 1e20 * 1e-10),
    ],
)
def test_decimal_multiplication(a_str: str, b_str: str, expected_val: float) -> None:
    res = perform_grs_arithmetic(a_str, b_str, "decimal", "multiplication")
    assert res.hexadecimal == _float_to_hex(expected_val)
    assert res.decimal == repr(expected_val)
    assert res.special_case is None
    assert any("Step 1:" in s for s in res.steps)
    assert any("Step 5:" in s for s in res.steps)


@pytest.mark.parametrize(
    "a_hex,b_hex",
    [
        ("4028000000000000", "3FE0000000000000"),  # 12.0 * 0.5
        ("3FF0000000000001", "3FF0000000000001"),  # (1 + 2^-52)^2
        ("7FEFFFFFFFFFFFFF", "3FE0000000000000"),  # max normal * 0.5
    ],
)
def test_hex_multiplication(a_hex: str, b_hex: str) -> None:
    res = perform_grs_arithmetic(a_hex, b_hex, "hex", "multiplication")
    expected = _hex_to_float(a_hex) * _hex_to_float(b_hex)
    assert res.hexadecimal == _float_to_hex(expected)


# --- GRS rounding edge cases ------------------------------------------------


def test_grs_sticky_bit_and_ties_to_even() -> None:
    # 1.0 + 2^-53 is exact tie (G=1, R=0, S=0) with even LSB=0 -> stays 1.0
    tie_even_down = perform_grs_arithmetic(
        "3FF0000000000000", "3CA0000000000000", "hex", "addition"
    )
    assert tie_even_down.hexadecimal == "3FF0000000000000"
    assert any("exact tie" in s and "keep even" in s for s in tie_even_down.steps)

    # (1.0 + 2^-52) + 2^-53 is exact tie with odd LSB=1 -> rounds up to 1.0 + 2*2^-52
    tie_odd_up = perform_grs_arithmetic(
        "3FF0000000000001", "3CA0000000000000", "hex", "addition"
    )
    assert tie_odd_up.hexadecimal == "3FF0000000000002"
    assert any("exact tie" in s and "round up to even" in s for s in tie_odd_up.steps)

    # 1.0 + (2^-53 + 2^-105): Sticky bit S=1 breaks the tie -> rounds up
    sticky_up = perform_grs_arithmetic(
        "3FF0000000000000", "3CA0000000000001", "hex", "addition"
    )
    assert sticky_up.hexadecimal == "3FF0000000000001"
    assert any("S=1" in s for s in sticky_up.steps)


def test_grs_subtraction_and_rounding_carry() -> None:
    # 1.0 - (2^-54 + 2^-106): guard/sticky affects subtraction near boundary
    a = 1.0
    b = -(2**-54 + 2**-106)
    res = perform_grs_arithmetic(_float_to_hex(a), _float_to_hex(b), "hex", "addition")
    assert res.hexadecimal == _float_to_hex(a + b)

    # Rounding carry-out into next exponent: (2 - 2^-52) + 2^-53 -> 2.0
    carry_res = perform_grs_arithmetic(
        "3FFFFFFFFFFFFFFF", "3CA0000000000000", "hex", "addition"
    )
    assert carry_res.hexadecimal == "4000000000000000"
    assert any("carried into new bit" in s for s in carry_res.steps)


# --- Special & edge cases ---------------------------------------------------


def test_signed_zeros_and_cancellation() -> None:
    # 1.5 + (-1.5) -> +0
    cancel = perform_grs_arithmetic("1.5", "-1.5", "decimal", "addition")
    assert cancel.hexadecimal == "0000000000000000"
    assert cancel.special_case == "Positive zero"

    # -0 + -0 -> -0
    neg_zero_sum = perform_grs_arithmetic("-0", "-0", "decimal", "addition")
    assert neg_zero_sum.hexadecimal == "8000000000000000"
    assert neg_zero_sum.special_case == "Negative zero"

    # +0 + -0 -> +0 (RNTE)
    mixed_zero_sum = perform_grs_arithmetic("0", "-0", "decimal", "addition")
    assert mixed_zero_sum.hexadecimal == "0000000000000000"

    # -0 * 2.0 -> -0; -0 * -2.0 -> +0
    neg_zero_mul = perform_grs_arithmetic("-0", "2.0", "decimal", "multiplication")
    assert neg_zero_mul.hexadecimal == "8000000000000000"
    pos_zero_mul = perform_grs_arithmetic("-0", "-2.0", "decimal", "multiplication")
    assert pos_zero_mul.hexadecimal == "0000000000000000"


def test_denormalized_and_underflow() -> None:
    # Denormalized addition
    denorm_add = perform_grs_arithmetic("1e-310", "1e-310", "decimal", "addition")
    assert denorm_add.hexadecimal == _float_to_hex(1e-310 + 1e-310)
    assert denorm_add.special_case == "Denormalized number."

    # Gradual underflow in multiplication -> denormalized
    denorm_mul = perform_grs_arithmetic("1e-308", "1e-10", "decimal", "multiplication")
    assert denorm_mul.hexadecimal == _float_to_hex(1e-308 * 1e-10)
    assert denorm_mul.special_case == "Denormalized number."

    # Complete underflow to zero
    underflow = perform_grs_arithmetic("1e-200", "1e-200", "decimal", "multiplication")
    assert underflow.hexadecimal == "0000000000000000"
    assert underflow.special_case is not None
    assert "Underflow" in underflow.special_case


def test_overflow_infinity_and_nan() -> None:
    # Overflow to +inf and -inf
    ovf_add = perform_grs_arithmetic("1e308", "1e308", "decimal", "addition")
    assert ovf_add.hexadecimal == "7FF0000000000000"
    assert ovf_add.special_case is not None and "Overflow" in ovf_add.special_case

    ovf_mul = perform_grs_arithmetic("-1e200", "1e200", "decimal", "multiplication")
    assert ovf_mul.hexadecimal == "FFF0000000000000"
    assert ovf_mul.special_case is not None and "Overflow" in ovf_mul.special_case

    # Infinity arithmetic
    inf_add = perform_grs_arithmetic("inf", "5", "decimal", "addition")
    assert inf_add.hexadecimal == "7FF0000000000000"

    inf_sub = perform_grs_arithmetic("inf", "-inf", "decimal", "addition")
    assert inf_sub.hexadecimal == "7FF8000000000000"
    assert math.isnan(_hex_to_float(inf_sub.hexadecimal))

    zero_inf = perform_grs_arithmetic("0", "inf", "decimal", "multiplication")
    assert zero_inf.hexadecimal == "7FF8000000000000"

    neg_inf_mul = perform_grs_arithmetic("-inf", "2", "decimal", "multiplication")
    assert neg_inf_mul.hexadecimal == "FFF0000000000000"

    # NaN propagation
    nan_add = perform_grs_arithmetic("nan", "1", "decimal", "addition")
    assert nan_add.hexadecimal == "7FF8000000000000"

    nan_mul = perform_grs_arithmetic("2", "nan", "decimal", "multiplication")
    assert nan_mul.hexadecimal == "7FF8000000000000"


# --- Bit fields & validation ------------------------------------------------


def test_bit_fields_and_spacing() -> None:
    res = perform_grs_arithmetic("1.5", "-2.25", "decimal", "multiplication")
    # -3.375 -> C00B000000000000
    assert res.hexadecimal == "C00B000000000000"
    assert res.sign_bit == "1"
    assert res.exponent_bits == "10000000000"
    assert res.mantissa_bits == "1011" + "0" * 48
    assert res.binary_spaced == f"{res.sign_bit} {res.exponent_bits} {res.mantissa_bits}"


@pytest.mark.parametrize(
    "a_str,b_str,fmt,op",
    [
        ("1234", "3FF0000000000000", "hex", "addition"),
        ("ZZZZZZZZZZZZZZZZ", "3FF0000000000000", "hex", "addition"),
        ("abc", "1.0", "decimal", "addition"),
        ("1.0", "2.0", "decimal", "subtraction"),
    ],
)
def test_validation_errors(a_str: str, b_str: str, fmt: str, op: str) -> None:
    with pytest.raises(ValueError):
        perform_grs_arithmetic(a_str, b_str, fmt, op)  # type: ignore[arg-type]
