"""Tab 1: Decimal to IEEE 754 Binary 64-bit Converter."""

import streamlit as st

from core.converter import decimal_to_binary64


def render_converter_tab() -> None:
    """Render the Decimal to Binary64 converter tab."""
    st.subheader("Decimal to IEEE 754 Double-Precision (Binary64)")
    st.caption("Convert a decimal number into spaced binary and hexadecimal.")

    decimal_input = st.text_input(
        "Decimal Number",
        placeholder="e.g., -12.375, 0, inf, nan",
        key="conv_decimal_input",
    )

    if st.button("Convert", type="primary", key="conv_submit"):
        if not decimal_input.strip():
            st.warning("Please enter a decimal number.")
            return
        try:
            result = decimal_to_binary64(decimal_input.strip())
            st.code(result.binary_spaced, language=None)
            st.code(result.hexadecimal, language=None)
        except NotImplementedError:
            st.info("Placeholder: `core.converter.decimal_to_binary64` is not implemented yet.")
