"""Tab 2: Rounding Methods Demonstrator."""

import streamlit as st

from core.rounding import round_value
from ui.layout import ROUND_NUMBER_WIDTH, SELECT_WIDTH, TARGET_DIGITS_WIDTH


def render_rounding_tab() -> None:
    """Render the Rounding Methods tab."""
    st.subheader("Rounding Methods")
    st.caption("Compare chopping, round-up, round-down, and round-to-nearest ties-to-even.")

    with st.container(horizontal=True):
        value_input = st.text_input(
            "Input Number",
            placeholder="e.g., 3.14159 or 1.01101",
            key="round_value_input",
            width=ROUND_NUMBER_WIDTH,
        )
        input_format = st.selectbox(
            "Input Format",
            options=["decimal", "binary"],
            key="round_input_format",
            width=SELECT_WIDTH,
        )

    target_digits = st.number_input(
        "Target Digits / Bits",
        min_value=0,
        max_value=64,
        value=4,
        step=1,
        key="round_target_digits",
        width=TARGET_DIGITS_WIDTH,
    )

    if st.button("Round", type="primary", key="round_submit"):
        if not value_input.strip():
            st.warning("Please enter a number to round.")
            return
        try:
            result = round_value(value_input.strip(), input_format, int(target_digits))
            st.write("Chopping:", result.chopping)
            st.write("Round-up:", result.round_up)
            st.write("Round-down:", result.round_down)
            st.write("Round-to-nearest (ties-to-even):", result.round_to_nearest_ties_to_even)
        except NotImplementedError:
            st.info("Placeholder: `core.rounding.round_value` is not implemented yet.")
