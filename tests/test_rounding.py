"""Placeholder tests for core.rounding."""

import pytest

from core.rounding import round_value


def test_round_value_not_implemented() -> None:
    """Verify stub raises NotImplementedError until implemented."""
    with pytest.raises(NotImplementedError):
        round_value("3.14159", "decimal", 2)
