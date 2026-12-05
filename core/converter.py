"""Feature 1: Convert decimal to IEEE 754 binary double-precision (binary64)."""

import re
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction

# --- binary64 constants -----------------------------------------------------
FRAC_BITS = 52
BIAS = 1023
EMIN = -1022  # smallest normal exponent
EMAX = 1023  # largest exponent
HIDDEN = 1 << FRAC_BITS  # the hidden leading 1
FRAC_MASK = HIDDEN - 1

# digits with an optional point and an optional exponent, like 12.5 or .5e-3
NUMBER = re.compile(r"([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]+)?")


# result of converting a decimal number to IEEE 754 binary64
@dataclass
class ConversionResult:
    """Result of converting a decimal number to IEEE 754 binary64."""

    binary_spaced: str
    hexadecimal: str
    sign_bit: str
    exponent_bits: str
    mantissa_bits: str
    special_case: str | None = None
    steps: list[str] = field(default_factory=list)


def parse_decimal(text: str) -> tuple[int, str, Fraction]:
    """
    Split user text into (sign, kind, |value|)
    kind is 'nan', 'inf', 'zero' or 'finite' and bad input raises ValueError
    """
    body = text.strip()
    if not body:
        raise ValueError("Please enter a decimal number.")

    sign = 1 if body[0] == "-" else 0
    if body[0] in "+-":
        body = body[1:]

    if body.lower() in ("inf", "infinity"):
        return sign, "inf", Fraction(0)
    if body.lower() == "nan":
        return sign, "nan", Fraction(0)
    if not NUMBER.fullmatch(body):
        raise ValueError(f"'{text.strip()}' is not a valid decimal number.")

    d = Decimal(body)
    if d == 0:
        return sign, "zero", Fraction(0)
    # clamp extreme exponents so inputs like 1e999999999 don't hang
    if d.adjusted() > 400:
        return sign, "finite", Fraction(10) ** 400
    if d.adjusted() < -400:
        return sign, "finite", Fraction(1, 10**400)
    return sign, "finite", Fraction(d)


# largest integer e where 2^e <= x
def floor_log2(x: Fraction) -> int:
    n, d = x.numerator, x.denominator
    e = n.bit_length() - d.bit_length()
    fits = n >= (d << e) if e >= 0 else (n << -e) >= d
    return e if fits else e - 1


# round to a whole number using ties-to-even and say what happened
def round_half_even(x: Fraction) -> tuple[int, str]:
    whole, rest = divmod(x.numerator, x.denominator)
    if rest == 0:
        return whole, "exact (no rounding needed)"
    if 2 * rest < x.denominator:
        return whole, "inexact: below halfway -> rounded down"
    if 2 * rest > x.denominator:
        return whole + 1, "inexact: above halfway -> rounded up"
    if whole % 2 == 1:
        return whole + 1, "inexact: exactly halfway (tie) -> rounded up to the even neighbour"
    return whole, "inexact: exactly halfway (tie) -> kept the even neighbour"


# write x in binary, enough digits to see all 53 significant bits
def binary_expansion(x: Fraction, e: int) -> str:
    whole = x.numerator // x.denominator
    rest = x - whole
    bits = ""
    while rest and len(bits) < 56 - e:
        rest *= 2
        bit = int(rest)
        rest -= bit
        bits += str(bit)
    return f"{whole:b}.{bits or '0'}" + ("..." if rest else "")


def build_result(sign: int, exp_field: int, frac: int, special: str | None, steps: list[str]) -> ConversionResult:
    bits = (sign << 63) | (exp_field << FRAC_BITS) | frac
    result = ConversionResult(
        binary_spaced=f"{sign} {exp_field:011b} {frac:052b}",
        hexadecimal=f"{bits:016X}",
        sign_bit=str(sign),
        exponent_bits=f"{exp_field:011b}",
        mantissa_bits=f"{frac:052b}",
        special_case=special,
        steps=steps,
    )
    steps.append("Final result")
    steps.append(f"  Binary (sign | exponent | fraction): {result.binary_spaced}")
    steps.append(f"  Hexadecimal: {result.hexadecimal}")
    return result


def decimal_to_binary64(decimal_input: str) -> ConversionResult:
    """Convert a decimal string to IEEE 754 binary64 representation.

    Args:
        decimal_input: Decimal number as string (supports normal, denormalized,
            zero, infinity, and NaN cases).

    Returns:
        ConversionResult containing spaced binary, hexadecimal, bit fields,
        and any special-case label.

    Raises:
        ValueError: if the input is not a valid decimal number
    """
    sign, kind, x = parse_decimal(decimal_input)
    sign_name = "Negative" if sign else "Positive"
    steps = [
        f"Input: {decimal_input.strip()}",
        f"Step 1: Sign bit = {sign} ({sign_name.lower()})",
    ]

    # --- special inputs -----------------------------------------------------
    if kind == "nan":
        steps.append("Step 2: NaN -> exponent = all 1s (2047), fraction != 0 (quiet NaN: leading fraction bit 1).")
        return build_result(sign, 0x7FF, 1 << 51, "NaN (Not a Number)", steps)
    if kind == "inf":
        steps.append("Step 2: Infinity -> exponent = all 1s (2047), fraction = 0.")
        return build_result(sign, 0x7FF, 0, f"{sign_name} infinity", steps)
    if kind == "zero":
        steps.append("Step 2: Zero -> exponent = all 0s, fraction = all 0s (the sign bit distinguishes +0 and -0).")
        return build_result(sign, 0, 0, f"{sign_name} zero", steps)

    # --- finite, non-zero ---------------------------------------------------
    e = floor_log2(x)
    if -64 <= e <= 63:
        steps.append(f"Step 2: Convert |x| to binary: {binary_expansion(x, e)}")
    else:
        steps.append("Step 2: Convert |x| to binary (expansion too long to display, skipped).")

    if e < EMIN:
        steps.append(f"Step 3: |x| is below 2^{EMIN}, so it is denormalized: use exponent {EMIN} and a leading 0 instead of 1.")
        e = EMIN
    else:
        steps.append(f"Step 3: Normalize: 2^{e} <= |x| < 2^{e + 1}, so |x| = 1.xxx x 2^{e}")

    # scale so the significand becomes a whole number, then round it
    mant, how = round_half_even(x * Fraction(2) ** (FRAC_BITS - e))
    steps.append("Step 4: Keep 53 significant bits (1 hidden + 52 fraction), rounding to nearest, ties-to-even")
    steps.append(f"        {how}")
    if mant == 1 << 53:  # rounding carried into a new bit
        mant >>= 1
        e += 1
        steps.append(f"        Rounding carried into a new bit -> renormalize, exponent becomes {e}")

    if e > EMAX:
        steps.append(f"        Exponent {e} exceeds {EMAX} -> overflow.")
        return build_result(sign, 0x7FF, 0, f"Overflow: too large for binary64, becomes {sign_name.lower()} infinity.", steps)

    # exponent field stays 0 for denormalized numbers (no hidden 1)
    exp_field = e + BIAS if mant >= HIDDEN else 0
    frac = mant & FRAC_MASK

    if exp_field:
        steps.append(f"Step 5: Biased exponent = {e} + {BIAS} = {exp_field} -> {exp_field:011b}")
    else:
        steps.append(f"Step 5: Biased exponent field = 0 -> {exp_field:011b}")
    steps.append(f"Step 6: Fraction (52 bits, hidden bit dropped) = {frac:052b}")

    special = None
    if mant == 0:
        special = "Underflow: too small for binary64, rounds to zero."
    elif exp_field == 0:
        special = "Denormalized number."
    return build_result(sign, exp_field, frac, special, steps)