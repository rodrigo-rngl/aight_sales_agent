import streamlit as st


def set_page_configurations() -> None:
    st.set_page_config(page_title="Aight - Login",
                       layout="centered", initial_sidebar_state="collapsed")
    st.title("🔐 Login")


def show_login_form() -> None:
    with st.form("login_form"):
        with st.container(horizontal_alignment="center"):
            st.image("src/data/img/google_logo.png", width=40)
            st.form_submit_button("Log In with Google",
                                  on_click=st.login)


def main() -> None:
    set_page_configurations()
    if st.user.is_logged_in:
        st.switch_page(
            'pages/sales_agent_page.py')

    show_login_form()
