"""Tab 3: GRS Arithmetic (Addition & Multiplication)."""

import streamlit as st

from core.arithmetic import perform_grs_arithmetic
from ui.layout import OPERAND_WIDTH, SELECT_WIDTH


def render_arithmetic_tab() -> None:
    """Render the GRS Arithmetic tab."""
    st.subheader("IEEE 754 Binary64 Arithmetic (GRS Method)")
    st.caption("Perform addition or multiplication with step-by-step Guard, Round, Sticky trace.")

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
            if result.special_case:
                st.write("Special case:", result.special_case)
            if result.steps:
                st.markdown("**Step-by-step solution**")
                for step in result.steps:
                    st.write(step)
        except NotImplementedError:
            st.info("Placeholder: `core.arithmetic.perform_grs_arithmetic` is not implemented yet.")
        except ValueError as error:
            st.error(str(error))
