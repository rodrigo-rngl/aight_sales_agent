import streamlit as st


def log_out() -> None:
    st.logout()
    st.switch_page(
        'pages/login_page.py')
