import streamlit as st

from src.interface_adapters.presentation.components.sales_agent.chat_input import (
    get_first_customer_request,
    get_next_customer_request,
)
from src.interface_adapters.presentation.components.sales_agent.chat_renderer import (
    show_conversation_history_messages,
)
from src.interface_adapters.presentation.components.sales_agent.sidebar import show_sidebar
from src.interface_adapters.presentation.services.sales_agent.message_flow_service import (
    handle_incoming_new_chat_messages,
)
from src.interface_adapters.presentation.state.sales_agent_state import (
    initialize_customer_profile_state,
    is_terminal_intent,
)


def main() -> None:
    st.set_page_config(
        page_title="Aight – Central de Atendimento",
        initial_sidebar_state="expanded",
    )

    initialize_customer_profile_state()

    show_sidebar()

    if not st.session_state.get("first_request_already_sended", True):
        get_first_customer_request()
        st.stop()

    st.session_state.conversation_component = st.container(border=True)
    with st.session_state.conversation_component:
        if st.session_state.conversation_history.messages:
            show_conversation_history_messages()

        if st.session_state.get("request_received", False):
            handle_incoming_new_chat_messages()

        st.session_state.customer_request_getters_component = st.empty()

        if not st.session_state.get("is_generating_response", False):
            if is_terminal_intent():
                st.success(
                    body="A nossa interação se encerra por aqui...\nFoi um prazer atender você! 🫶🏼\n\nSe você nos acessar novamente ou reiniciar a página, uma nova conversa zerada será criada para sua nova interação.\n\nTe vejo em breve! Abraço! 🫂"
                )
                st.stop()

            with st.session_state.customer_request_getters_component.container():
                get_next_customer_request()


if __name__ == "__main__":
    main()
