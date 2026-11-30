"""Placeholder tests for core.converter."""

import pytest

from core.converter import decimal_to_binary64


def test_decimal_to_binary64_not_implemented() -> None:
    """Verify stub raises NotImplementedError until implemented."""
    with pytest.raises(NotImplementedError):
        decimal_to_binary64("1.0")
