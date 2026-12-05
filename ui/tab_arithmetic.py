"""Tab 3: GRS Arithmetic (Addition & Multiplication)."""

import streamlit as st

from core.arithmetic import perform_grs_arithmetic
from ui.layout import (
    BINARY64_OUTPUT_WIDTH,
    DECIMAL_OUTPUT_WIDTH,
    EXPONENT_OUTPUT_WIDTH,
    FRACTION_OUTPUT_WIDTH,
    HEX_OUTPUT_WIDTH,
    OPERAND_WIDTH,
    SELECT_WIDTH,
    SIGN_OUTPUT_WIDTH,
    STEPS_OUTPUT_WIDTH,
)


def render_arithmetic_tab() -> None:
    """Render the GRS Arithmetic tab."""
    st.subheader("IEEE 754 Binary64 Arithmetic (GRS Method)")
    st.caption("Perform addition or multiplication with step-by-step Guard, Round, Sticky trace.")

    with st.form("arith_form"):
        with st.container(horizontal=True):
            input_format = st.selectbox(
                "Operand Format",
                options=["decimal", "hex"],
                key="arith_input_format",
                width=SELECT_WIDTH,
            )
            operation = st.selectbox(
                "Operation",
                options=["addition", "multiplication"],
                key="arith_operation",
                width=SELECT_WIDTH,
            )

        with st.container(horizontal=True):
            operand_a = st.text_input(
                "Operand A",
                placeholder="e.g., 1.5 or 3FF8000000000000",
                key="arith_operand_a",
                width=OPERAND_WIDTH,
            )
            operand_b = st.text_input(
                "Operand B",
                placeholder="e.g., 2.25 or 4002000000000000",
                key="arith_operand_b",
                width=OPERAND_WIDTH,
            )

        submitted = st.form_submit_button("Calculate", type="primary")
    st.caption("Decimal mode accepts standard numbers, scientific notation, -0, inf, -inf, and nan. Hex mode expects 16 hex digits.")

    if not submitted:
        return

    if not operand_a.strip() or not operand_b.strip():
        st.warning("Please enter both operands.")
        return

    try:
        result = perform_grs_arithmetic(
            operand_a.strip(),
            operand_b.strip(),
            input_format,
            operation,
        )
    except ValueError as exc:
        st.error(str(exc))
        return

    if result.special_case:
        st.info(f"Special case: {result.special_case}")

    st.markdown("**Binary** (sign | exponent | fraction)")
    st.code(result.binary_spaced, language=None, width=BINARY64_OUTPUT_WIDTH)

    st.markdown("**Hexadecimal**")
    st.code(result.hexadecimal, language=None, width=HEX_OUTPUT_WIDTH)

    st.markdown("**Decimal**")
    st.code(result.decimal, language=None, width=DECIMAL_OUTPUT_WIDTH)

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

    with st.expander("Step-by-step GRS solution", expanded=True):
        st.code("\n".join(result.steps), language="text", width=STEPS_OUTPUT_WIDTH)
