"""Feature 2: Demonstrate IEEE 754 rounding methods."""

from dataclasses import dataclass
from typing import Literal

InputFormat = Literal["decimal", "binary"]


@dataclass
class RoundingResult:
    """Rounded outputs across all four rounding modes."""

    chopping: str
    round_up: str
    round_down: str
    round_to_nearest_ties_to_even: str


def round_value(
    value_input: str,
    input_format: InputFormat,
    target_digits: int,
) -> RoundingResult:
    """Round a decimal or binary number to the target number of digits/bits.

    Args:
        value_input: Number string in decimal or binary format.
        input_format: Either 'decimal' or 'binary'.
        target_digits: Target number of digits (decimal) or bits (binary).

    Returns:
        RoundingResult with chopping, round-up, round-down, and
        round-to-nearest ties-to-even results.
    """
    raise NotImplementedError("round_value is not implemented yet.")
