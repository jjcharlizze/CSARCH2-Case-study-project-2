"""Tab 3: GRS Arithmetic (Addition & Multiplication)."""

import streamlit as st

from core.arithmetic import perform_grs_arithmetic


def render_arithmetic_tab() -> None:
    """Render the GRS Arithmetic tab."""
    st.subheader("IEEE 754 Binary64 Arithmetic (GRS Method)")
    st.caption("Perform addition or multiplication with step-by-step Guard, Round, Sticky trace.")

    col_fmt, col_op = st.columns(2)
    with col_fmt:
        input_format = st.selectbox(
            "Operand Format",
            options=["decimal", "hex"],
            key="arith_input_format",
        )
    with col_op:
        operation = st.selectbox(
            "Operation",
            options=["addition", "multiplication"],
            key="arith_operation",
        )

    col_a, col_b = st.columns(2)
    with col_a:
        operand_a = st.text_input(
            "Operand A",
            placeholder="e.g., 1.5 or 3FF8000000000000",
            key="arith_operand_a",
        )
    with col_b:
        operand_b = st.text_input(
            "Operand B",
            placeholder="e.g., 2.25 or 4002000000000000",
            key="arith_operand_b",
        )

    if st.button("Calculate", type="primary", key="arith_submit"):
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
            st.write("Binary:", result.binary_spaced)
            st.write("Hexadecimal:", result.hexadecimal)
            st.write("Decimal:", result.decimal)
        except NotImplementedError:
            st.info("Placeholder: `core.arithmetic.perform_grs_arithmetic` is not implemented yet.")
