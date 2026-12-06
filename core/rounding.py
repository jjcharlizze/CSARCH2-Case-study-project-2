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


def round_value(value_input: str, input_format: InputFormat, target_digits: int) -> RoundingResult:
    """Round a decimal or binary number to the target number of digits/bits."""

    # Clean 
    num_str = value_input.strip()
    sign = "-" if num_str.startswith("-") else ""
    num_str = num_str.lstrip("+-")

    # Check input
    if not num_str or num_str == "." or num_str.count(".") > 1 or target_digits < 0:
        raise ValueError("Invalid input.")

    # Decimal/binary setup
    base = 10 if input_format == "decimal" else 2
    halfway_digit = "5" if base == 10 else "1"
    allowed_digits = "0123456789" if base == 10 else "01"

    # Split before n after the dot
    before_dot, _, after_dot = num_str.partition(".")
    before_dot = before_dot or "0"
    if any(c not in allowed_digits for c in before_dot + after_dot):
        raise ValueError("Invalid digits for selected format.")

    # Keep target digits n save the dropped ones
    padded_after = after_dot.ljust(target_digits, "0")
    kept_after = padded_after[:target_digits]
    dropped = padded_after[target_digits:]

    # Helper to build the final result (adds 1 from right to left if add_one=True)
    def fresult(add_one: bool) -> str:
        digits = list(before_dot + kept_after)

        if add_one:
            carry = 1
            for i in range(len(digits) - 1, -1, -1):  
                new_digit = int(digits[i]) + carry
                if new_digit == base:
                    digits[i] = "0"
                    carry = 1
                else:
                    digits[i] = str(new_digit)
                    carry = 0
                    break
            if carry == 1:
                digits.insert(0, "1")  

        # Split back into before n after dot
        if target_digits == 0:
            whole = "".join(digits)
            frac = ""
        else:
            whole = "".join(digits[:-target_digits])
            frac = "".join(digits[-target_digits:])

        whole = whole.lstrip("0") or "0"  # Extra leading zeros gone

        # Remove minus sign if the final number is zero
        if whole == "0" and all(c == "0" for c in frac):
            final_sign = ""
        else:
            final_sign = sign

        return f"{final_sign}{whole}.{frac}" if frac else f"{final_sign}{whole}"

    
    has_extra = any(c != "0" for c in dropped)
    last_kept = int((kept_after or before_dot)[-1])

    # Rounding modes
    chopping = fresult(False)
    round_up = fresult(sign == "" and has_extra)
    round_down = fresult(sign == "-" and has_extra)

    if not dropped or dropped[0] < halfway_digit:
        nearest = fresult(False)  
    elif dropped[0] > halfway_digit or any(c != "0" for c in dropped[1:]):
        nearest = fresult(True)   
    else:
        nearest = fresult(last_kept % 2 == 1)  # If tie n odd round up

    return RoundingResult(chopping, round_up, round_down, nearest)