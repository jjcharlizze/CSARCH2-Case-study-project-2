"""Tab 1: Decimal to IEEE 754 Binary 64-bit Converter."""

import streamlit as st

from core.converter import decimal_to_binary64


def render_converter_tab() -> None:
    """Render the Decimal to Binary64 converter tab."""
    st.subheader("Decimal to IEEE 754 Double-Precision (Binary64)")
    st.caption("Convert a decimal number into spaced binary and hexadecimal.")

    # a form makes pressing Enter submit just like clicking the button
    with st.form("conv_form"):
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
    st.code(result.binary_spaced, language=None)

    st.markdown("**Hexadecimal**")
    st.code(result.hexadecimal, language=None)

    col_s, col_e, col_m = st.columns([1, 2, 6])
    with col_s:
        st.markdown("**Sign**")
        st.code(result.sign_bit, language=None)
    with col_e:
        st.markdown("**Exponent (11 bits)**")
        st.code(result.exponent_bits, language=None)
    with col_m:
        st.markdown("**Fraction (52 bits)**")
        st.code(result.mantissa_bits, language=None)

    with st.expander("Step-by-step conversion", expanded=True):
        st.code("\n".join(result.steps), language="text")