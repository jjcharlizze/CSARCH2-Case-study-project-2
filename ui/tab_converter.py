"""Tab 1: Decimal to IEEE 754 Binary 64-bit Converter."""

import streamlit as st

from core.converter import decimal_to_binary64
from ui.layout import (
    BINARY64_OUTPUT_WIDTH,
    CONV_FORM_WIDTH,
    EXPONENT_OUTPUT_WIDTH,
    FRACTION_OUTPUT_WIDTH,
    HEX_OUTPUT_WIDTH,
    SIGN_OUTPUT_WIDTH,
    STEPS_OUTPUT_WIDTH,
)


def render_converter_tab() -> None:
    """Render the Decimal to Binary64 converter tab."""
    st.subheader("Decimal to IEEE 754 Double-Precision (Binary64)")
    st.caption("Convert a decimal number into spaced binary and hexadecimal.")

    # a form makes pressing Enter submit just like clicking the button
    with st.form("conv_form", width=CONV_FORM_WIDTH):
        decimal_input = st.text_input(
            "Decimal Number",
            placeholder="e.g., -12.375, 0, inf, nan",
            key="conv_decimal_input",
        )
        submitted = st.form_submit_button("Convert", type="primary")
    st.caption("Also accepts scientific notation such as 1.5e-3, -0, inf, -inf, and nan.")

    if not submitted:
        return

    if not decimal_input.strip():
        st.warning("Please enter a decimal number.")
        return

    try:
        result = decimal_to_binary64(decimal_input.strip())
    except ValueError as exc:
        st.error(str(exc))
        return

    if result.special_case:
        st.info(f"Special case: {result.special_case}")

    st.markdown("**Binary** (sign | exponent | fraction)")
    st.code(result.binary_spaced, language=None, width=BINARY64_OUTPUT_WIDTH)

    st.markdown("**Hexadecimal**")
    st.code(result.hexadecimal, language=None, width=HEX_OUTPUT_WIDTH)

    with st.container(horizontal=True):
        with st.container(width=SIGN_OUTPUT_WIDTH):
            st.markdown("**Sign**")
            st.code(result.sign_bit, language=None, width="stretch")
        with st.container(width=EXPONENT_OUTPUT_WIDTH):
            st.markdown("**Exponent (11 bits)**")
            st.code(result.exponent_bits, language=None, width="stretch")
        with st.container(width=FRACTION_OUTPUT_WIDTH):
            st.markdown("**Fraction (52 bits)**")
            st.code(result.mantissa_bits, language=None, width="stretch")

    with st.expander("Step-by-step conversion", expanded=True):
        st.code("\n".join(result.steps), language="text", width=STEPS_OUTPUT_WIDTH)