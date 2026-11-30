"""Feature 3: Perform IEEE 754 binary64 arithmetic (addition & multiplication) using GRS."""

from dataclasses import dataclass, field
from typing import Literal

OperandFormat = Literal["decimal", "hex"]
OperationType = Literal["addition", "multiplication"]


@dataclass
class ArithmeticResult:
    """Step-by-step GRS arithmetic solution and final IEEE 754 binary64 result."""

    steps: list[str] = field(default_factory=list)
    binary_spaced: str = ""
    hexadecimal: str = ""
    decimal: str = ""
    special_case: str | None = None


def perform_grs_arithmetic(
    operand_a: str,
    operand_b: str,
    input_format: OperandFormat,
    operation: OperationType,
) -> ArithmeticResult:
    """Perform addition or multiplication using the Guard, Round, Sticky (GRS) method.

    Args:
        operand_a: First operand in decimal or IEEE 754 hexadecimal format.
        operand_b: Second operand in decimal or IEEE 754 hexadecimal format.
        input_format: Either 'decimal' or 'hex'.
        operation: Either 'addition' or 'multiplication'.

    Returns:
        ArithmeticResult containing step-by-step trace and final outputs in
        spaced binary, hexadecimal, and decimal.
    """
    raise NotImplementedError("perform_grs_arithmetic is not implemented yet.")
