import streamlit as st


@st.dialog("Oops! Problema! 🤦🏻‍♂️", dismissible=False)
def show_error_dialog_box(message: str | None = None) -> None:
    if message is None:
        message = 'Ocorreu um erro no nosso servidor... \nPor favor, volte mais tarde!'

    st.error(message, icon="🚨")

    st.stop()
