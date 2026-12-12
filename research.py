from pathlib import Path
import streamlit as st

st.title("Research")
st.markdown(Path(__file__).with_name("RESEARCH.md").read_text())
