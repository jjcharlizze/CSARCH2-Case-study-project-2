"""Placeholder tests for core.arithmetic."""

import pytest

from core.arithmetic import perform_grs_arithmetic


def test_perform_grs_arithmetic_not_implemented() -> None:
    """Verify stub raises NotImplementedError until implemented."""
    with pytest.raises(NotImplementedError):
        perform_grs_arithmetic("1.5", "2.25", "decimal", "addition")
