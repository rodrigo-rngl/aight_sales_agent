from typing import Literal, Optional

import streamlit as st
from pydantic import ValidationError

from src.application.data_transfer_objects.CustomerRequest import CustomerRequest
from src.config.logger_config import setup_logger
from src.interface_adapters.presentation.components.error_dialog_box import show_error_dialog_box

logger = setup_logger(name="sales_agent_request_factory")

CustomerIntent = Literal[
    "GET_TO_KNOW_THE_PRODUCT",
    "GET_TO_KNOW_THE_COMPANY",
    "ANWSER_QUALIFICATION_QUESTIONS",
    "EXPOSE_HIS_PAIN",
    "GET_TO_KNOW_ABOUT_THE_PRODUCT_PRICE",
    "SEE_EXAMPLE",
    "GENERATE_PROPOSAL",
    "SCHEDULE_CALL",
    "PURCHASE",
    "REJECT",
    "WAIT",
    "FOLLOW_UP_LATER",
]
CurrentStageSalesFunnel = Literal[
    "NEW_CUSTOMER",
    "CUSTOMER_QUALIFICATION",
    "SUBMISSION_OF_PROPOSAL",
    "CUSTOMER_WON",
    "CUSTOMER_LOST",
]
NeedsRetrieval = Optional[Literal["Diagnóstico de Maturidade Digital", "Aight"]]


def create_customer_request_by_chat_buttons(
    customer_message: str,
    customer_intent: CustomerIntent,
    current_stage_sales_funnel: CurrentStageSalesFunnel,
    needs_retrieval: NeedsRetrieval,
) -> None:
    try:
        customer_request = CustomerRequest(
            customer_message=customer_message,
            customer_intent=customer_intent,
            current_stage_sales_funnel=current_stage_sales_funnel,
            customer_profile=st.session_state.customer_profile_data,
            needs_retrieval=needs_retrieval,
        )

        st.session_state.current_customer_request = customer_request
    except ValidationError as e:
        logger.error("Erro de validação ao criar CustomerRequest", exc_info=e)
        show_error_dialog_box()

    st.session_state.first_request_already_sended = True
    st.session_state.request_received = True

    st.session_state.customer_request_getters_component.empty()
    st.session_state.conversation_component.empty()
