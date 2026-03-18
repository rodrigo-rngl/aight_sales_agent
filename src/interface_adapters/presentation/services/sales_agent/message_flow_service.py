import streamlit as st
from pydantic import ValidationError

from src.application.data_transfer_objects.AssistantResponse import AssistantResponse
from src.application.data_transfer_objects.ConversationUpdaterInput import ConversationUpdaterInput
from src.application.data_transfer_objects.CustomerRequest import CustomerRequest
from src.application.use_cases.ConversationHistoryUpdater import ConversationHistoryUpdater
from src.application.use_cases.CustomerMessageContextClassifier import CustomerMessageContextClassifier
from src.config.logger_config import setup_logger
from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError
from src.errors.FileImportError import FileImportError
from src.exceptions.CustomerMessageRejectedException import CustomerMessageRejectedException
from src.interface_adapters.presentation.app_resources import get_assistant_response_generator
from src.interface_adapters.presentation.components.error_dialog_box import show_error_dialog_box
from src.interface_adapters.presentation.components.run_async_use_case_app import run_async_use_case_app
from src.interface_adapters.presentation.components.sales_agent.chat_renderer import (
    post_assistant_response,
    post_customer_message,
)

logger = setup_logger(name="sales_agent_message_flow_service")


def validate_customer_message_context() -> None:
    try:
        customer_message_context_validator = run_async_use_case_app(
            CustomerMessageContextClassifier().classify(
                customer_request_message=st.session_state.customer_request_message,
                previous_customer_sales_funnel_stage=str(
                    getattr(
                        st.session_state.get("current_customer_request"),
                        "current_stage_sales_funnel",
                        "NEW_CUSTOMER",
                    )
                ),
                previous_customer_intent=str(
                    getattr(
                        st.session_state.get("current_customer_request"),
                        "customer_intent",
                    )
                ),
                previous_assistant_response_message=getattr(
                    st.session_state.get("current_assistant_response"),
                    "assistant_message",
                    None,
                ),
            )
        )

        if customer_message_context_validator.customer_request:
            customer_request = CustomerRequest(
                customer_message=customer_message_context_validator.customer_request.customer_message,
                customer_profile=st.session_state.customer_profile_data,
                customer_intent=customer_message_context_validator.customer_request.customer_intent,
                current_stage_sales_funnel=customer_message_context_validator.customer_request.current_stage_sales_funnel,
                needs_retrieval=customer_message_context_validator.customer_request.needs_retrieval,
            )

            st.session_state.customer_request_message = None
            st.session_state.current_customer_request = customer_request

    except CustomerMessageRejectedException as e:
        logger.exception(
            "Mensagem rejeitada pelo classificador de contexto do cliente.",
            exc_info=e,
        )
        st.session_state.current_customer_request_is_rejected = True

    except ValidationError as e:
        logger.error("Erro de validação ao criar CustomerRequest", exc_info=e)
        show_error_dialog_box()

    except FailedCriticalDependencyError as e:
        logger.error(
            "Erro crítico em dependência usada pelo classificador de contexto de mensagem do cliente",
            exc_info=e,
        )
        show_error_dialog_box()


def set_assistant_response(assistant_message: str) -> None:
    assistant_response = AssistantResponse(assistant_message=assistant_message)
    st.session_state.current_assistant_response = assistant_response


def assemble_personalized_assistant_message() -> None:
    if st.session_state.get("current_customer_request_is_rejected", False):
        assistant_message = (
            "A sua solicitação não é válida para o contexto deste chatbot! Por favor, realize outra solicitação."
        )
        set_assistant_response(assistant_message)

        return

    if st.session_state.current_customer_request.customer_intent == "SCHEDULE_CALL":
        assistant_message = f"""
            Maravilha! Irei enviar uma agenda com os próximos horários disponíveis para conversarmos no seu e-mail cadastrado ({st.session_state.customer_profile_data.email}). Por favor, fique de olho na sua caixa de entrada ou até mesmo na sua caixa de spam!
            A partir de agora, os nosso atendentes da Aight irão te guiar para finalizar a contratação do Diagnóstico de Maturidade Digital exclusivamente pelo e-mail ou WhatsApp.

            Obrigado novamente pela confiança - já começo a preparar tudo e fico à disposição para qualquer dúvida. 🙂"""
        set_assistant_response(assistant_message)

        return

    if st.session_state.current_customer_request.customer_intent == "SEE_EXAMPLE":
        assistant_message = (
            "Abaixo está um exemplo de como é estruturado o nosso Diagnóstico de Maturidade Digital!"
        )
        set_assistant_response(assistant_message)

        return

    if st.session_state.current_customer_request.customer_intent == "PURCHASE":
        assistant_message = f"""
            Parabéns, {st.session_state.customer_profile_data.name} - excelente decisão! 🎉
            Obrigado pela confiança na Aight; vamos cuidar para que esse diagnóstico gere clareza prática para a {st.session_state.customer_profile_data.company.company_name}.

            Próximo passo operacional: vou enviar para o seu e-mail {st.session_state.customer_profile_data.email} a proposta comercial e o link de pagamento.

            Assim que o pagamento for confirmado, encaminharemos o formulário do Diagnóstico para coleta de dados; lembrando que o relatório final é entregue em até 1 dia útil após o envio do formulário preenchido.

            Obrigado novamente pela confiança - já começo a preparar tudo e fico à disposição para qualquer dúvida. 🙂
            """
        set_assistant_response(assistant_message)

        return

    if st.session_state.current_customer_request.customer_intent == "REJECT":
        assistant_message = f"""
            {st.session_state.customer_profile_data.name} - obrigado pelo retorno e por dedicar seu tempo para avaliar nossa proposta. Entendo perfeitamente e respeito sua decisão. 🙏

            Se, no futuro, você quiser realizar outro atendimento, esclarecer alguma dúvida ou até pedir um exemplo do diagnóstico, estaremos à disposição.

            Desejo sucesso na {st.session_state.customer_profile_data.company.company_name} e, quando precisar de apoio para esclarecer questões de digitalização, conte com a Aight. Até breve!
            """
        set_assistant_response(assistant_message)

        return


def generate_assistant_response() -> None:
    st.session_state.current_assistant_response = None

    if st.session_state.get("customer_request_message", None):
        validate_customer_message_context()

    assemble_personalized_assistant_message()

    if st.session_state.current_assistant_response:
        return

    try:
        assistant_response = run_async_use_case_app(
            get_assistant_response_generator().generate_response(
                customer_request=st.session_state.current_customer_request,
                conversation_id=st.session_state.conversation_history.id,
                first_generation=True
                if not st.session_state.conversation_history.messages
                else False,
            )
        )

        st.session_state.current_assistant_response = assistant_response
        return

    except FailedCriticalDependencyError as e:
        logger.error(
            "Erro crítico em dependência usada para gerar a resposta do assistente.",
            exc_info=e,
        )
        show_error_dialog_box()

    except FileImportError as e:
        logger.error(
            "Erro crítico em dependência usada para importar arquivos necessários para gerar a resposta do assistente.",
            exc_info=e,
        )
        show_error_dialog_box()


def store_conversation_history_messages() -> None:
    st.session_state.conversation_history.messages.append(
        {
            "role": "user",
            "content": st.session_state.current_customer_request.model_dump_json(),
        }
    )

    st.session_state.conversation_history.messages.append(
        {
            "role": "assistant",
            "content": st.session_state.current_assistant_response.model_dump_json(),
        }
    )


def update_conversation_status() -> None:
    if (
        st.session_state.current_customer_request.current_stage_sales_funnel
        in ["CUSTOMER_WON", "CUSTOMER_LOST"]
        or st.session_state.current_customer_request.customer_intent == "SCHEDULE_CALL"
    ):
        conversation_status = "CLOSED"
    else:
        conversation_status = "OPEN"
    try:
        conversation_updater_input = ConversationUpdaterInput(
            conversation_id=st.session_state.conversation_history.id,
            conversation_status=conversation_status,
            current_stage_sales_funnel=st.session_state.current_customer_request.current_stage_sales_funnel,
        )

        run_async_use_case_app(
            ConversationHistoryUpdater().update(
                conversation_updater_input=conversation_updater_input
            )
        )

    except FailedCriticalDependencyError as e:
        logger.error(
            "Erro crítico em dependência usada para atualizar o histórico de conversa do cliente.",
            exc_info=e,
        )
        show_error_dialog_box()


def handle_incoming_new_chat_messages() -> None:
    st.session_state.is_generating_response = True
    post_customer_message()

    with st.spinner("Gerando resposta...", show_time=True):
        generate_assistant_response()

        store_conversation_history_messages()

        post_assistant_response()

    update_conversation_status()

    st.session_state.request_received = False
    st.session_state.customer_request_message = None
    st.session_state.is_generating_response = False
