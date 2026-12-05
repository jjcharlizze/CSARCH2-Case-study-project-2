"""Shared page and widget width constants and layout helpers for the UI."""

import streamlit as st

PAGE_MAX_WIDTH_PX = 850

# input widget widths (px)
CONV_FORM_WIDTH = 420
ROUND_NUMBER_WIDTH = 480
SELECT_WIDTH = 180
TARGET_DIGITS_WIDTH = 180
OPERAND_WIDTH = 340

# output widget widths (px or "stretch")
BINARY64_OUTPUT_WIDTH = 640
HEX_OUTPUT_WIDTH = 220
SIGN_OUTPUT_WIDTH = 90
EXPONENT_OUTPUT_WIDTH = 170
FRACTION_OUTPUT_WIDTH = 520
DECIMAL_OUTPUT_WIDTH = 360
STEPS_OUTPUT_WIDTH = "stretch"


def apply_page_layout() -> None:
    """Cap the centered main block container width to PAGE_MAX_WIDTH_PX."""
    st.markdown(
        f"""
        <style>
        .stMainBlockContainer, .block-container {{
            max-width: {PAGE_MAX_WIDTH_PX}px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
