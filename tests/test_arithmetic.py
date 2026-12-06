"""Placeholder tests for core.arithmetic."""

import pytest

from core.arithmetic import perform_grs_arithmetic


@pytest.mark.parametrize(
    "a, b, input_format, expected_hex, expected_grs",
    [
        ("1.5", "2.25", "decimal", "400E000000000000", "Guard = 0, Round = 0, Sticky = 0."),
        ("3FF0000000000000", "3CA0000000000000", "hex", "3FF0000000000000", "Guard = 1, Round = 0, Sticky = 0."),
        ("3FF0000000000000", "3CA0000000000001", "hex", "3FF0000000000001", "Guard = 1, Round = 0, Sticky = 1."),
    ],
)
def test_grs_addition(a, b, input_format, expected_hex, expected_grs):
    result = perform_grs_arithmetic(a, b, input_format, "addition")

    assert result.hexadecimal == expected_hex
    assert expected_grs in result.steps
