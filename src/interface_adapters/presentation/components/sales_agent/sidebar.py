from pathlib import Path

import streamlit as st

from src.interface_adapters.presentation.components.log_out import log_out


def write_about_description() -> None:
    description_path = Path("src/data/chatbot_descriptions/sales_agent/about.md")
    description = description_path.read_text(encoding="utf-8")

    st.markdown(description, unsafe_allow_html=False)


def show_sidebar() -> None:
    with st.sidebar:
        st.image("src/data/img/aight_cover.svg")

        with st.expander("ℹ️ Como funciona a Central de Atendimento Aight?", expanded=True):
            write_about_description()
        st.button(
            "Log out",
            icon=":material/logout:",
            type="primary",
            width="stretch",
            on_click=log_out,
        )

        st.caption("Feito por [Rodrigo Rangel](www.linkedin.com/in/rodrigo-rngl/).")
