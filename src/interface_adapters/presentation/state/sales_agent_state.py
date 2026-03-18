import streamlit as st

from src.interface_adapters.presentation.components.customer_profile import get_customer_profile_data

TERMINAL_INTENTS = ["SCHEDULE_CALL", "PURCHASE", "REJECT"]


def initialize_customer_profile_state() -> None:
    if (
        "customer_profile_data" not in st.session_state
        or st.session_state.customer_profile_data is None
    ):
        get_customer_profile_data()

        if (
            not st.session_state.get("conversation_history", False)
            or not st.session_state.conversation_history.messages
        ):
            st.session_state.first_request_already_sended = False


def is_terminal_intent() -> bool:
    return st.session_state.current_customer_request.customer_intent in TERMINAL_INTENTS
