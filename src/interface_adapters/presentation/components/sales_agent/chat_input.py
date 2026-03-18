import streamlit as st

from src.config.logger_config import setup_logger
from src.interface_adapters.presentation.components.error_dialog_box import show_error_dialog_box
from src.interface_adapters.presentation.components.sales_agent.action_buttons import (
    show_get_to_know_buttons,
    show_sales_funnel_buttons,
)

logger = setup_logger(name="sales_agent_chat_input")


def set_customer_message_by_chat_message() -> None:
    if st.session_state.get("user_input", False):
        st.session_state.customer_request_message = st.session_state.user_input
    elif st.session_state.get("first_user_input", False):
        st.session_state.customer_request_message = st.session_state.first_user_input
    else:
        logger.error(
            "Nenhuma mensagem de solicitação do cliente foi encontrada para processar o contexto da mensagem.",
            exc_info=None,
        )
        show_error_dialog_box()

    st.session_state.first_request_already_sended = True
    st.session_state.request_received = True

    st.session_state.customer_request_getters_component.empty()
    st.session_state.conversation_component.empty()


def get_first_customer_request_by_chat_input() -> None:
    st.chat_input(
        placeholder="Pode perguntar...",
        on_submit=set_customer_message_by_chat_message,
        key="first_user_input",
    )


def get_first_customer_request() -> None:
    st.session_state.conversation_component = st.container(
        border=False,
        height=450,
        vertical_alignment="distribute",
        gap="large",
    )
    with st.session_state.conversation_component:
        st.markdown(
            "<h2 style='text-align: center;'>Olá! Como posso te ajudar?</h2>",
            unsafe_allow_html=True,
        )

        st.session_state.customer_request_getters_component = st.empty()
        with st.session_state.customer_request_getters_component.container():
            show_get_to_know_buttons()
            get_first_customer_request_by_chat_input()


def get_customer_request_by_chat_input() -> None:
    st.chat_input(
        placeholder="Pode perguntar...",
        on_submit=set_customer_message_by_chat_message,
        key="user_input",
    )


def get_customer_request_by_chat_buttons() -> None:
    if st.session_state.current_customer_request.customer_intent != "ANWSER_QUALIFICATION_QUESTIONS":
        show_sales_funnel_buttons()


def get_next_customer_request() -> None:
    get_customer_request_by_chat_buttons()
    get_customer_request_by_chat_input()
