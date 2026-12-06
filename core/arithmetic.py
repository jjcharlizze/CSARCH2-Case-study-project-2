"""Feature 3: Perform IEEE 754 binary64 arithmetic (addition & multiplication) using GRS."""

import re
import struct

from dataclasses import dataclass, field
from typing import Literal
from core.converter import (BIAS, EMAX, EMIN, FRAC_BITS, FRAC_MASK, HIDDEN, decimal_to_binary64,)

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


def _parse_operand(text: str, input_format: OperandFormat) -> int:
    if input_format == "decimal":
        return int(decimal_to_binary64(text).hexadecimal, 16)

    digits = text.strip().lower().removeprefix("0x")
    if re.fullmatch(r"[0-9a-f]{16}", digits) is None:
        raise ValueError("Enter 16 hexadecimal digits for a Binary64 operand.")
    return int(digits, 16)

@dataclass(frozen=True)
class Operand:
    sign: int
    kind: Literal["normal", "denormalized", "zero", "infinity", "nan"]
    exponent: int | None
    significand: int | None


def _decode_operand(bits: int) -> Operand:
    sign = bits >> 63
    exponent_field = (bits >> FRAC_BITS) & 0x7FF
    fraction = bits & FRAC_MASK

    if exponent_field == 0x7FF:
        kind = "nan" if fraction else "infinity"
        return Operand(sign, kind, None, None)

    if exponent_field == 0:
        kind = "denormalized" if fraction else "zero"
        return Operand(sign, kind, EMIN, fraction)

    return Operand(sign, "normal", exponent_field - BIAS, HIDDEN | fraction)


def _format_result(bits: int, steps: list[str], special_case: str | None = None,) -> ArithmeticResult:
    binary = f"{bits:064b}"
    value = struct.unpack(">d", bits.to_bytes(8, "big"))[0]

    return ArithmeticResult(
        steps=steps,
        binary_spaced=f"{binary[0]} {binary[1:12]} {binary[12:]}",
        hexadecimal=f"{bits:016X}",
        decimal=repr(value),
        special_case=special_case,
    )


# --- GRS addition ---


def _add_grs(a: Operand, b: Operand) -> ArithmeticResult:
    """Add two Binary64 operands and record the GRS steps."""
    steps: list[str] = []

    if a.kind == "nan" or b.kind == "nan" or (a.kind == b.kind == "infinity" and a.sign != b.sign):
        steps.append("A NaN operand or opposite infinities produce NaN.")
        return _format_result(0x7FF8000000000000, steps, "NaN")

    if a.kind == "infinity" or b.kind == "infinity":
        infinity = a if a.kind == "infinity" else b
        steps.append("The infinite operand determines the result.")
        bits = (infinity.sign << 63) | 0x7FF0000000000000
        return _format_result(bits, steps, "Infinity")

    assert a.exponent is not None and b.exponent is not None
    assert a.significand is not None and b.significand is not None

    #express the operands in the same exponent, then add the signed significands
    aligned_exponent = max(a.exponent, b.exponent)
    power = min(a.exponent, b.exponent) - FRAC_BITS
    left = a.significand << (a.exponent - FRAC_BITS - power)
    right = b.significand << (b.exponent - FRAC_BITS - power)
    total = (-left if a.sign else left) + (-right if b.sign else right)

    steps.append(f"Align the operands at exponent {aligned_exponent}.")
    steps.append(f"Add the signed significands: exact sum = {total} * 2^{power}.")

    if total == 0:
        sign = a.sign & b.sign if a.kind == b.kind == "zero" else 0
        steps.append("The exact sum is zero.")
        return _format_result(sign << 63, steps, "Zero")

    sign = int(total < 0)
    magnitude = abs(total)
    exponent = max(EMIN, power + magnitude.bit_length() - 1)
    shift = exponent - FRAC_BITS - power
    guard = round_bit = sticky = 0

    if shift <= 0:
        kept = magnitude << -shift
    else:
        kept, discarded = divmod(magnitude, 1 << shift)
        guard = discarded >> (shift - 1)
        if shift >= 2:
            round_bit = (discarded >> (shift - 2)) & 1
        if shift > 2:
            sticky = int(bool(discarded & ((1 << (shift - 2)) - 1)))

    steps.append(f"Normalize using exponent {exponent}.")
    steps.append(f"Guard = {guard}, Round = {round_bit}, Sticky = {sticky}.")

    if guard and (round_bit or sticky or (kept & 1)):
        kept += 1
        steps.append("Round to nearest, ties to even: increment the significand.")
    else:
        steps.append("Round to nearest, ties to even: keep the significand.")

    if kept == HIDDEN << 1:
        kept >>= 1
        exponent += 1
        steps.append(f"Rounding carried into a new bit. Exponent becomes {exponent}.")

    if exponent > EMAX:
        steps.append("The exponent exceeds the Binary64 range.")
        return _format_result((sign << 63) | 0x7FF0000000000000, steps, "Overflow")

    exponent_field = exponent + BIAS if kept >= HIDDEN else 0
    bits = (sign << 63) | (exponent_field << FRAC_BITS) | (kept & FRAC_MASK)
    special_case = "Denormalized number" if exponent_field == 0 else None
    return _format_result(bits, steps, special_case)


# --- GRS multiplication ---


def _multiply_grs(a: Operand, b: Operand) -> ArithmeticResult:
    """Multiply two Binary64 operands and record the GRS steps."""
    raise NotImplementedError("GRS multiplication is not implemented yet.")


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
    
    a = _decode_operand(_parse_operand(operand_a, input_format))
    b = _decode_operand(_parse_operand(operand_b, input_format))

    if operation == "addition":
        return _add_grs(a, b)
    if operation == "multiplication":
        return _multiply_grs(a, b)

    raise ValueError(f"Unsupported arithmetic operation: {operation}")
