import streamlit as st
from dotenv import load_dotenv

from src.interface_adapters.presentation.app_resources import (
    get_assistant_response_generator,
    initialize_database_schema,
)

load_dotenv(override=True)


def main() -> None:
    initialize_database_schema()
    get_assistant_response_generator()
    st.switch_page('pages/login_page.py')


if __name__ == "__main__":
    main()
