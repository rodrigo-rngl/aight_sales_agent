import streamlit as st

from src.interface_adapters.presentation.services.sales_agent.request_factory import (
    CurrentStageSalesFunnel,
    CustomerIntent,
    NeedsRetrieval,
    create_customer_request_by_chat_buttons,
)


def handle_chat_button_click(
    label: str,
    *,
    column,
    customer_message: str,
    customer_intent: CustomerIntent,
    current_stage_sales_funnel: CurrentStageSalesFunnel,
    needs_retrieval: NeedsRetrieval,
) -> None:
    args = (
        customer_message,
        customer_intent,
        current_stage_sales_funnel,
        needs_retrieval,
    )

    column.button(
        label,
        use_container_width=True,
        on_click=create_customer_request_by_chat_buttons,
        args=args,
    )


def show_get_to_know_buttons(
    current_stage_sales_funnel: CurrentStageSalesFunnel = "NEW_CUSTOMER",
) -> None:
    col1, col2 = st.columns([2, 3])

    handle_chat_button_click(
        "🏢 Conhecer a Aight",
        column=col1,
        customer_message="Quero conhecer mais sobre a Aight!",
        customer_intent="GET_TO_KNOW_THE_COMPANY",
        current_stage_sales_funnel=current_stage_sales_funnel,
        needs_retrieval="Aight",
    )
    handle_chat_button_click(
        "🔍 Conhecer Diagnóstico de Maturidade Digital",
        column=col2,
        customer_message="Quero conhecer mais sobre o Diagnóstico de Maturidade Digital!",
        customer_intent="GET_TO_KNOW_THE_PRODUCT",
        current_stage_sales_funnel=current_stage_sales_funnel,
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )


def show_customer_qualification_forward_buttons() -> None:
    col1, col2 = st.columns(2)

    handle_chat_button_click(
        "☝🏼 Quero responder às perguntas!",
        column=col1,
        customer_message="Quero responder as perguntas propostas, para que você possa compreender melhor o meu cenário!",
        customer_intent="ANWSER_QUALIFICATION_QUESTIONS",
        current_stage_sales_funnel="CUSTOMER_QUALIFICATION",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )
    handle_chat_button_click(
        "📊 Meus sistemas não se integram...",
        column=col2,
        customer_message="Meu principal problema é que os sistemas que uso não se integram e isso atrapalha o dia a dia.",
        customer_intent="EXPOSE_HIS_PAIN",
        current_stage_sales_funnel="CUSTOMER_QUALIFICATION",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )
    handle_chat_button_click(
        "📉 Faltam dados para decisão...",
        column=col1,
        customer_message="O maior problema é que faltam dados e indicadores para tomar decisões com segurança.",
        customer_intent="EXPOSE_HIS_PAIN",
        current_stage_sales_funnel="CUSTOMER_QUALIFICATION",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )
    handle_chat_button_click(
        "🔄 Muito retrabalho manual...",
        column=col2,
        customer_message="Tenho muito retrabalho manual e processos repetitivos por falta de automação.",
        customer_intent="EXPOSE_HIS_PAIN",
        current_stage_sales_funnel="CUSTOMER_QUALIFICATION",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )


def show_submission_of_proposal_forward_buttons() -> None:
    col1, col2 = st.columns(2)

    handle_chat_button_click(
        "💰 Qual o valor do diagnóstico?",
        column=col1,
        customer_message="Qual o preço do Diagnóstico de Maturidade Digital?",
        customer_intent="GET_TO_KNOW_ABOUT_THE_PRODUCT_PRICE",
        current_stage_sales_funnel="SUBMISSION_OF_PROPOSAL",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )
    handle_chat_button_click(
        "📄 Quero ver um exemplo do DMD!",
        column=col2,
        customer_message="Qual o valor do Diagnóstico de Maturidade Digital?",
        customer_intent="SEE_EXAMPLE",
        current_stage_sales_funnel="CUSTOMER_QUALIFICATION",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )


def show_submission_of_proposal_buttons() -> None:
    col1, col2, col3 = st.columns(3)

    handle_chat_button_click(
        "📝 Gerar proposta resumida!",
        column=col1,
        customer_message="Quero que você gere uma proposta comercial resumida do Diagnóstico de Maturidade Digital.",
        customer_intent="GENERATE_PROPOSAL",
        current_stage_sales_funnel="SUBMISSION_OF_PROPOSAL",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )
    handle_chat_button_click(
        "📄 Quero ver um exemplo do DMD!",
        column=col2,
        customer_message="Quero ver um exemplo de como é o relatório do Diagnóstico de Maturidade Digital.",
        customer_intent="SEE_EXAMPLE",
        current_stage_sales_funnel="SUBMISSION_OF_PROPOSAL",
        needs_retrieval="Diagnóstico de Maturidade Digital",
    )
    handle_chat_button_click(
        "📅 Agendar uma conversa conosco!",
        column=col3,
        customer_message="Quero agendar uma conversa para finalizar a contratação do diagnóstico!",
        customer_intent="SCHEDULE_CALL",
        current_stage_sales_funnel="CUSTOMER_WON",
        needs_retrieval=None,
    )


def show_decision_buttons() -> None:
    col1, col2 = st.columns(2)

    handle_chat_button_click(
        "✅ Quero contratar!",
        column=col1,
        customer_message="Realmente o diagnóstico faz sentido para a minha situação. Quero contratar!",
        customer_intent="PURCHASE",
        current_stage_sales_funnel="CUSTOMER_WON",
        needs_retrieval=None,
    )
    handle_chat_button_click(
        "❌ Por agora não. Obrigado!",
        column=col2,
        customer_message="Não me interessei por agora! Mas, obrigado!",
        customer_intent="REJECT",
        current_stage_sales_funnel="CUSTOMER_LOST",
        needs_retrieval=None,
    )
    handle_chat_button_click(
        "🤔 Ainda estou avaliando...",
        column=col1,
        customer_message="Ainda estou avaliando e quero tirar mais algumas dúvidas antes de avançar.",
        customer_intent="WAIT",
        current_stage_sales_funnel="SUBMISSION_OF_PROPOSAL",
        needs_retrieval=None,
    )
    handle_chat_button_click(
        "🔜 Contratarei mais tarde!",
        column=col2,
        customer_message="Certamente irei contratar, mas preciso de mais tempo! Voltarei em breve!",
        customer_intent="FOLLOW_UP_LATER",
        current_stage_sales_funnel="CUSTOMER_WON",
        needs_retrieval=None,
    )


def show_sales_funnel_buttons() -> None:
    sales_funnel_stage = st.session_state.current_customer_request.current_stage_sales_funnel
    if sales_funnel_stage == "NEW_CUSTOMER":
        show_customer_qualification_forward_buttons()
        show_get_to_know_buttons()
    elif sales_funnel_stage == "CUSTOMER_QUALIFICATION":
        show_submission_of_proposal_forward_buttons()
        show_get_to_know_buttons(
            current_stage_sales_funnel="CUSTOMER_QUALIFICATION")
    elif sales_funnel_stage == "SUBMISSION_OF_PROPOSAL":
        show_submission_of_proposal_buttons()
        show_decision_buttons()
