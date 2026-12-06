"""Feature 3: Perform IEEE 754 binary64 arithmetic (addition & multiplication) using GRS."""

import re
import struct

from dataclasses import dataclass, field
from typing import Literal
from core.converter import (BIAS, EMAX, EMIN, FRAC_BITS, FRAC_MASK, HIDDEN, decimal_to_binary64,)

OperandFormat = Literal["decimal", "hex"]
OperationType = Literal["addition", "multiplication"]

QNAN_BITS = 0x7FF8000000000000
INF_EXP = 0x7FF
GRS_BITS = 3


@dataclass
class ArithmeticResult:
    """Step-by-step GRS arithmetic solution and final IEEE 754 binary64 result."""

    steps: list[str] = field(default_factory=list)
    binary_spaced: str = ""
    hexadecimal: str = ""
    decimal: str = ""
    special_case: str | None = None
    sign_bit: str = ""
    exponent_bits: str = ""
    mantissa_bits: str = ""


def _parse_operand(text: str, input_format: OperandFormat) -> int:
    """Parse a decimal or 16-digit hexadecimal operand into a 64-bit integer."""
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
    """Decode a 64-bit integer into an Operand with sign, kind, exponent, and significand."""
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


def _pack_bits(sign: int, exp_field: int, frac: int) -> int:
    """Pack sign, 11-bit biased exponent, and 52-bit fraction into a 64-bit integer."""
    return (sign << 63) | (exp_field << FRAC_BITS) | frac


def _format_result(bits: int, steps: list[str], special_case: str | None = None) -> ArithmeticResult:
    """Format a 64-bit IEEE 754 result into spaced binary, hex, decimal, and bit fields."""
    binary = f"{bits:064b}"
    value = struct.unpack(">d", bits.to_bytes(8, "big"))[0]

    return ArithmeticResult(
        steps=steps,
        binary_spaced=f"{binary[0]} {binary[1:12]} {binary[12:]}",
        hexadecimal=f"{bits:016X}",
        decimal=repr(value),
        special_case=special_case,
        sign_bit=binary[0],
        exponent_bits=binary[1:12],
        mantissa_bits=binary[12:],
    )


def _format_sig_grs(sig_grs: int) -> str:
    """Format a [significand | G | R | S] integer as binary with G, R, S bits."""
    sig = sig_grs >> GRS_BITS
    g = (sig_grs >> 2) & 1
    r = (sig_grs >> 1) & 1
    s = sig_grs & 1
    int_part = sig >> FRAC_BITS
    frac_part = sig & FRAC_MASK
    return f"{int_part:b}.{frac_part:052b} | G={g} R={r} S={s}"


def _format_operand_sci(op: Operand) -> str:
    """Format a decoded Binary64 operand in binary scientific notation."""
    sign_str = "-" if op.sign else "+"
    if op.kind == "nan":
        return "NaN"
    if op.kind == "infinity":
        return f"{sign_str}Infinity"
    if op.kind == "zero":
        return f"{sign_str}0"
    frac = op.significand & FRAC_MASK
    if op.kind == "denormalized":
        return f"{sign_str}0.{frac:052b} x 2^{op.exponent} (denormalized)"
    return f"{sign_str}1.{frac:052b} x 2^{op.exponent}"


def _round_grs_rnte(sig_grs: int, exp: int, steps: list[str]) -> tuple[int, int, str]:
    """Round [53-bit significand | G | R | S] using IEEE 754 RNTE."""
    sig = sig_grs >> GRS_BITS
    g = (sig_grs >> 2) & 1
    r = (sig_grs >> 1) & 1
    s = sig_grs & 1
    lsb = sig & 1

    if g == 0:
        if r == 0 and s == 0:
            note = "G=0, R=0, S=0 -> exact, no rounding needed"
        else:
            note = f"G={g}, R={r}, S={s} (< 1/2 ulp) -> round down (truncate)"
        round_up = False
    elif r == 1 or s == 1:
        note = f"G={g}, R={r}, S={s} (> 1/2 ulp) -> round up (+1 ulp)"
        round_up = True
    elif lsb == 1:
        note = f"G=1, R=0, S=0 (exact tie) and LSB=1 (odd) -> round up to even"
        round_up = True
    else:
        note = f"G=1, R=0, S=0 (exact tie) and LSB=0 (even) -> keep even"
        round_up = False

    if round_up:
        sig += 1

    steps.append(f"Step 4: Round (RNTE with GRS): {note}")
    if sig == (1 << (FRAC_BITS + 1)):
        sig >>= 1
        exp += 1
        steps.append(f"        Rounding carried into new bit -> renormalize, exponent becomes {exp}")

    return sig, exp, note


def _finalize_finite(sign: int, sig: int, exp: int, steps: list[str]) -> ArithmeticResult:
    """Pack a rounded finite result into IEEE 754 binary64, handling overflow/underflow."""
    sign_name = "negative" if sign else "positive"
    if exp > EMAX:
        steps.append(f"        Exponent {exp} exceeds {EMAX} -> overflow to {sign_name} infinity.")
        bits = _pack_bits(sign, INF_EXP, 0)
        binary = f"{bits:064b}"
        steps.append("Final result")
        steps.append(f"  Binary (sign | exponent | fraction): {binary[0]} {binary[1:12]} {binary[12:]}")
        steps.append(f"  Hexadecimal: {bits:016X}")
        return _format_result(
            bits,
            steps,
            special_case=f"Overflow: exceeds binary64 range, becomes {sign_name} infinity.",
        )

    exp_field = exp + BIAS if sig >= HIDDEN else 0
    frac = sig & FRAC_MASK
    special_case = None
    if sig == 0:
        special_case = "Underflow: too small for binary64, rounds to zero."
    elif exp_field == 0:
        special_case = "Denormalized number."

    bits = _pack_bits(sign, exp_field, frac)
    binary = f"{bits:064b}"
    steps.append("Final result")
    steps.append(f"  Sign = {sign} ({sign_name}), Biased Exponent = {exp_field} ({exp_field:011b}), Fraction = {frac:052b}")
    steps.append(f"  Binary (sign | exponent | fraction): {binary[0]} {binary[1:12]} {binary[12:]}")
    steps.append(f"  Hexadecimal: {bits:016X}")
    return _format_result(bits, steps, special_case)


def _operand_bits(op: Operand) -> tuple[int, str | None]:
    """Reconstruct 64-bit representation and special_case for an existing finite Operand."""
    if op.kind == "denormalized":
        return _pack_bits(op.sign, 0, op.significand & FRAC_MASK), "Denormalized number."
    return _pack_bits(op.sign, op.exponent + BIAS, op.significand & FRAC_MASK), None


# --- GRS addition ---


def _add_grs(a: Operand, b: Operand) -> ArithmeticResult:
    """Add two Binary64 operands and record the GRS steps."""
    steps = [
        f"Operand A: {_format_operand_sci(a)}",
        f"Operand B: {_format_operand_sci(b)}",
    ]

    # Special cases
    if a.kind == "nan" or b.kind == "nan":
        steps.append("Special case: NaN input propagates as quiet NaN.")
        return _format_result(QNAN_BITS, steps, "NaN (Not a Number)")

    if a.kind == "infinity" and b.kind == "infinity":
        if a.sign != b.sign:
            steps.append("Special case: +Infinity + (-Infinity) is indeterminate -> NaN.")
            return _format_result(QNAN_BITS, steps, "Invalid operation (∞ - ∞ = NaN)")
        label = "Negative infinity" if a.sign else "Positive infinity"
        steps.append(f"Special case: Infinity + Infinity with same sign -> {label}.")
        return _format_result(_pack_bits(a.sign, INF_EXP, 0), steps, label)

    if a.kind == "infinity":
        label = "Negative infinity" if a.sign else "Positive infinity"
        steps.append(f"Special case: Infinity + finite -> {label}.")
        return _format_result(_pack_bits(a.sign, INF_EXP, 0), steps, label)

    if b.kind == "infinity":
        label = "Negative infinity" if b.sign else "Positive infinity"
        steps.append(f"Special case: finite + Infinity -> {label}.")
        return _format_result(_pack_bits(b.sign, INF_EXP, 0), steps, label)

    if a.kind == "zero" and b.kind == "zero":
        res_sign = a.sign & b.sign
        label = "Negative zero" if res_sign else "Positive zero"
        steps.append(f"Special case: 0 + 0 -> {label}.")
        return _format_result(_pack_bits(res_sign, 0, 0), steps, label)

    if a.kind == "zero":
        bits, special = _operand_bits(b)
        steps.append("Special case: 0 + B = B.")
        return _format_result(bits, steps, special)

    if b.kind == "zero":
        bits, special = _operand_bits(a)
        steps.append("Special case: A + 0 = A.")
        return _format_result(bits, steps, special)

    # Step 1: Compare exponents and align binary points
    if b.exponent > a.exponent:
        big, small = b, a
        swapped = True
    else:
        big, small = a, b
        swapped = False

    exp_diff = big.exponent - small.exponent
    sig_big_grs = big.significand << GRS_BITS
    shifted = small.significand << GRS_BITS
    if exp_diff == 0:
        sig_small_grs = shifted
    elif exp_diff >= FRAC_BITS + 1 + GRS_BITS:
        sig_small_grs = 1  # all non-zero bits shifted past R into Sticky S=1
    else:
        sticky = 1 if (shifted & ((1 << exp_diff) - 1)) != 0 else 0
        sig_small_grs = (shifted >> exp_diff) | sticky

    order_note = " (swapped so larger exponent is first)" if swapped else ""
    steps.append(f"Step 1: Compare exponents & align binary points (shift smaller by {exp_diff} bits{order_note})")
    steps.append(f"        Larger  (2^{big.exponent}): {'-' if big.sign else '+'}{_format_sig_grs(sig_big_grs)}")
    steps.append(f"        Smaller (2^{big.exponent}): {'-' if small.sign else '+'}{_format_sig_grs(sig_small_grs)}")

    # Step 2: Add or subtract significands with G, R, S bits
    if big.sign == small.sign:
        result_sign = big.sign
        sum_grs = sig_big_grs + sig_small_grs
        op_desc = "Add significands (same signs)"
    else:
        op_desc = "Subtract significands (opposite signs)"
        if sig_big_grs >= sig_small_grs:
            result_sign = big.sign
            sum_grs = sig_big_grs - sig_small_grs
        else:
            result_sign = small.sign
            sum_grs = sig_small_grs - sig_big_grs

    if sum_grs == 0:
        steps.append(f"Step 2: {op_desc} -> exact cancellation (0)")
        steps.append("Final result: +0")
        return _format_result(_pack_bits(0, 0, 0), steps, "Positive zero")

    steps.append(f"Step 2: {op_desc} with GRS")
    steps.append(f"        Raw result (2^{big.exponent}): {'-' if result_sign else '+'}{_format_sig_grs(sum_grs)}")

    # Step 3: Normalize result & check for overflow/underflow
    exp = big.exponent
    norm_note = "already normalized"
    if sum_grs >= (1 << (FRAC_BITS + 1 + GRS_BITS)):
        sum_grs = (sum_grs >> 1) | (sum_grs & 1)
        exp += 1
        norm_note = "carry out -> shifted right 1 bit, incremented exponent"
    elif sum_grs < (1 << (FRAC_BITS + GRS_BITS)) and exp > EMIN:
        shift = min((FRAC_BITS + GRS_BITS) - (sum_grs.bit_length() - 1), exp - EMIN)
        sum_grs <<= shift
        exp -= shift
        norm_note = f"leading zeros -> shifted left {shift} bit(s), decremented exponent"
        if sum_grs < (1 << (FRAC_BITS + GRS_BITS)):
            norm_note += " (reached minimum exponent, denormalized)"

    steps.append(f"Step 3: Normalize & check overflow/underflow ({norm_note})")
    steps.append(f"        Normalized (2^{exp}): {'-' if result_sign else '+'}{_format_sig_grs(sum_grs)}")

    # Step 4: Round with G, R, S (RNTE) and renormalize if necessary
    sig, exp, _ = _round_grs_rnte(sum_grs, exp, steps)
    return _finalize_finite(result_sign, sig, exp, steps)


# --- GRS multiplication ---


def _multiply_grs(a: Operand, b: Operand) -> ArithmeticResult:
    """Multiply two Binary64 operands and record the GRS steps."""
    steps = [
        f"Operand A: {_format_operand_sci(a)}",
        f"Operand B: {_format_operand_sci(b)}",
    ]
    result_sign = a.sign ^ b.sign

    # Special cases
    if a.kind == "nan" or b.kind == "nan":
        steps.append("Special case: NaN input propagates as quiet NaN.")
        return _format_result(QNAN_BITS, steps, "NaN (Not a Number)")

    if (a.kind == "zero" and b.kind == "infinity") or (a.kind == "infinity" and b.kind == "zero"):
        steps.append("Special case: 0 x Infinity is indeterminate -> NaN.")
        return _format_result(QNAN_BITS, steps, "Invalid operation (0 × ∞ = NaN)")

    if a.kind == "infinity" or b.kind == "infinity":
        label = "Negative infinity" if result_sign else "Positive infinity"
        steps.append(f"Special case: Infinity multiplication -> {label}.")
        return _format_result(_pack_bits(result_sign, INF_EXP, 0), steps, label)

    if a.kind == "zero" or b.kind == "zero":
        label = "Negative zero" if result_sign else "Positive zero"
        steps.append(f"Special case: multiplication by zero -> {label}.")
        return _format_result(_pack_bits(result_sign, 0, 0), steps, label)

    # Step 1: Add exponents
    raw_exp = a.exponent + b.exponent
    biased_a = a.exponent + BIAS
    biased_b = b.exponent + BIAS
    steps.append(
        f"Step 1: Add exponents: unbiased {a.exponent} + {b.exponent} = {raw_exp} "
        f"(biased: {biased_a} + {biased_b} - {BIAS} = {biased_a + biased_b - BIAS})"
    )

    # Step 2: Multiply significands
    prod = a.significand * b.significand
    steps.append(
        f"Step 2: Multiply significands (53-bit x 53-bit -> {prod.bit_length()}-bit exact product) "
        f"at exponent 2^{raw_exp}"
    )

    # Step 3: Normalize product, extract G, R, S bits & check overflow/underflow
    msb = prod.bit_length() - 1
    norm_exp = raw_exp + (msb - 2 * FRAC_BITS)
    if norm_exp >= EMIN:
        final_exp = norm_exp
        shift = msb - (FRAC_BITS + GRS_BITS)
        if shift >= 0:
            sticky = 1 if (prod & ((1 << shift) - 1)) != 0 else 0
            prod_grs = (prod >> shift) | sticky
        else:
            prod_grs = prod << (-shift)
        norm_note = f"normalized exponent = {final_exp}"
    else:
        final_exp = EMIN
        shift = (FRAC_BITS - GRS_BITS) + EMIN - raw_exp
        if shift > prod.bit_length():
            prod_grs = 1
        elif shift > 0:
            sticky = 1 if (prod & ((1 << shift) - 1)) != 0 else 0
            prod_grs = (prod >> shift) | sticky
        else:
            prod_grs = prod << (-shift)
        norm_note = f"exponent {norm_exp} < {EMIN} -> gradual underflow (denormalized at 2^{EMIN})"

    steps.append(f"Step 3: Normalize & extract GRS bits ({norm_note})")
    steps.append(f"        Normalized (2^{final_exp}): {_format_sig_grs(prod_grs)}")

    # Step 4: Round with G, R, S (RNTE) and renormalize if necessary
    sig, exp, _ = _round_grs_rnte(prod_grs, final_exp, steps)

    # Step 5: Determine sign of product from signs of operands
    sign_desc = "negative (signs differ)" if result_sign else "positive (signs match)"
    steps.append(f"Step 5: Determine sign: {a.sign} XOR {b.sign} = {result_sign} -> {sign_desc}")
    return _finalize_finite(result_sign, sig, exp, steps)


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
