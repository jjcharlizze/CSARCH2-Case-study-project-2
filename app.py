"""Main Streamlit entry point for Machine 3: Binary 64-bit Floating-Point Machine."""

import streamlit as st

from ui.layout import apply_page_layout
from ui.tab_arithmetic import render_arithmetic_tab
from ui.tab_converter import render_converter_tab
from ui.tab_rounding import render_rounding_tab

st.set_page_config(
    page_title="Machine 3: Binary 64-bit Floating-Point Machine",
    layout="centered",
)
apply_page_layout()

st.title("Machine 3: Binary 64-bit Floating-Point Machine")
st.caption("IEEE 754 Binary Double-Precision Operations — Group 3")

tab1, tab2, tab3 = st.tabs([
    "1. Decimal to Binary64",
    "2. Rounding Methods",
    "3. GRS Arithmetic",
])

with tab1:
    render_converter_tab()

with tab2:
    render_rounding_tab()

with tab3:
    render_arithmetic_tab()
