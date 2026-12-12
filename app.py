"""Local Condition 3 study and evaluation."""
import streamlit as st

st.set_page_config(page_title="Factsheet tutor", page_icon=":material/menu_book:", layout="wide")
st.markdown("""
<style>
[data-testid=stMainBlockContainer]{padding:4.8rem clamp(1rem,3vw,3.5rem) 2rem;max-width:1680px}
[data-testid=stSidebarUserContent]{padding-top:1.25rem}
[data-testid=stMain] h1{font-size:1.85rem;letter-spacing:-.035em;padding:0 0 .25rem}
[data-testid=stMain] h2{font-size:1.3rem;letter-spacing:-.02em}
[data-testid=stSidebar] h3{font-size:1.05rem;padding:0}
[data-testid=stMetricValue]{font-size:1.55rem;font-weight:600}
[data-testid=stMetric]{border:1px solid #8883;padding:.65rem 1rem;border-radius:14px}
[data-testid=stVerticalBlockBorderWrapper]{border-radius:14px}
[data-testid=stHeader] [data-testid=stAppDeployButton]{display:none}
[data-testid=stSidebar] [data-testid=stVerticalBlock]{gap:.8rem}
.kicker{color:#766ce2;font-size:.73rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase}
</style>""", unsafe_allow_html=True)
st.navigation([
    st.Page("study.py", title="Factsheet tutor", icon=":material/menu_book:", default=True),
    st.Page("benchmark_page.py", title="Tutor benchmark", url_path="benchmark", icon=":material/bar_chart:"),
    st.Page("research.py", title="Research", icon=":material/library_books:"),
], position="top").run()
