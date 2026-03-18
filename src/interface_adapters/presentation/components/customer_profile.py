import time
import streamlit as st

from typing import Any, Dict

from pydantic import ValidationError

from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.application.data_transfer_objects.Company import Company
from src.application.data_transfer_objects.Customer import Customer
from src.application.data_transfer_objects.CustomerProfile import CustomerProfile
from src.application.data_transfer_objects.CustomerRequest import CustomerRequest
from src.application.data_transfer_objects.AssistantResponse import AssistantResponse

from src.application.use_cases.ConversationHistoryStarter import ConversationHistoryStarter
from src.application.use_cases.CustomerProfileDataStorage import CustomerProfileDataStorage
from src.application.use_cases.CustomerProfileDataRetriever import CustomerProfileDataRetriever

from src.interface_adapters.presentation.components.log_out import log_out
from src.interface_adapters.presentation.components.run_async_use_case_app import run_async_use_case_app
from src.interface_adapters.presentation.components.error_dialog_box import show_error_dialog_box

from src.config.logger_config import setup_logger
logger = setup_logger(name="customer_profile_component")


def __get_authenticated_email() -> str:
    if not st.user.is_logged_in or not st.user.email:
        log_out()

    return str(st.user.email)


def __retrieve_customer_profile_data_in_db() -> None:
    email = __get_authenticated_email()

    try:
        customer_profile = run_async_use_case_app(
            CustomerProfileDataRetriever().retrieve(email)
        )
        st.session_state.customer_profile_data = customer_profile
    except FailedCriticalDependencyError as e:
        logger.exception(
            "Exceção ao recuperar os dados do cliente no banco de dados.", exc_info=e)


def __render_customer_profile_fields() -> None:
    col1, col2 = st.columns(2)

    col1.text_input("Seu nome:", key="name")
    col1.text_input("Cargo na Empresa:", key="company_position")
    col1.text_input("Nome da Empresa:", key="company_name")

    col1.selectbox(
        "Área de Atuação",
        (
            "Comércio",
            "Educação",
            "Saúde e Bem-estar",
            "Tecnologia da Informação (TI)",
            "Marketing e Publicidade",
            "Serviços Jurídicos",
            "Serviços Contábeis",
            "Serviços Imobiliários",
            "Entreterimento e Cultura",
            "Audiovisual",
            "Outros",
        ),
        key="company_segment"
    )

    col2.text_area(
        "Descreva um pouco sobre seu negócio:",
        placeholder=(
            "Exemplo: A Aight tem como objetivo oferecer serviços de transformação digital "
            "para pequenos negócios, para que novos empreendedores possam crescer de maneira "
            "estruturada, orientada a dados, e com seus processos operacionais bem definidos, "
            "potencializados por novas ferramentas e tecnologias, como Automações com IA Generativa."
        ),
        height=153,
        key="about_description"
    )

    col2.number_input(
        "Quantos colaboradores o seu negócio possui?",
        min_value=0,
        max_value=100,
        step=1,
        key="number_employees"
    )

    col2.selectbox(
        "Qual é o faturamento médio mensal do seu negócio?",
        (
            "Não sei responder.",
            "Sem rendimento no momento.",
            "Até R$6 mil",
            "De R$6 mil a R$30 mil.",
            "Mais de R$30 mil.",
        ),
        key="monthly_revenue_range"
    )


def __print_customer_profile_data_errors() -> None:
    errors_dict = st.session_state.customer_profile_data_errors_dict

    friendly_field_names = {
        "name": "Seu nome",
        "company_position": "Cargo na Empresa",
        "company_name": "Nome da Empresa",
        "company_segment": "Área de Atuação",
        "number_employees": "Quantidade de colaboradores",
        "monthly_revenue_range": "Faturamento médio mensal",
        "about_description": "Descrição do negócio",
    }

    formatted_errors = "\n".join(
        [
            f"- O campo '{friendly_field_names[field]}' {errors_dict[field]}"
            for field in friendly_field_names
            if field in errors_dict
        ]
    )

    st.error("Por favor, corrija os seguintes campos:\n" +
             formatted_errors)

    st.session_state.customer_profile_data_errors_dict = dict()


def __get_customer_profile_payload() -> Dict[str, Any]:
    return {
        "name": st.session_state.get("name"),
        "company_position": st.session_state.get("company_position"),
        "company_name": st.session_state.get("company_name"),
        "company_segment": st.session_state.get("company_segment"),
        "number_employees": st.session_state.get("number_employees"),
        "monthly_revenue_range": st.session_state.get("monthly_revenue_range"),
        "about_description": st.session_state.get("about_description"),
    }


def __validate_customer_profile_data() -> None:
    customer_profile_payload = st.session_state.customer_profile_payload

    try:
        email = __get_authenticated_email()

        profile = CustomerProfile(
            name=customer_profile_payload['name'],
            email=email,
            company_position=customer_profile_payload['company_position'],
            company_name=customer_profile_payload['company_name'],
            company_segment=customer_profile_payload['company_segment'],
            number_employees=customer_profile_payload['number_employees'],
            monthly_revenue_range=customer_profile_payload['monthly_revenue_range'],
            about_description=customer_profile_payload['about_description'],
        )

        st.session_state.validation_placeholder.write(
            "Dados validados com sucesso! ✅")

    except ValidationError as e:
        st.session_state.validation_placeholder.write("Dados inválidos! ❌")

        st.session_state.customer_profile_data_errors_dict = dict()
        for err in e.errors():
            st.session_state.customer_profile_data_errors_dict[str(
                err['loc'][0])] = err['msg'].split(',')[1]
        return None

    company_dto = Company(
        company_name=profile.company_name,
        company_segment=profile.company_segment,
        number_employees=profile.number_employees,
        monthly_revenue_range=profile.monthly_revenue_range,
        about_description=profile.about_description
    )

    customer_dto = Customer(
        name=profile.name,
        email=profile.email,
        company_position=profile.company_position,
        company=company_dto
    )

    st.session_state.customer_profile_data = customer_dto


def __store_customer_profile_in_db() -> None:
    try:
        run_async_use_case_app(
            CustomerProfileDataStorage().store(st.session_state.customer_profile_data)
        )
    except FailedCriticalDependencyError as e:
        logger.error(
            "Erro ao armazenar os dados do cliente no banco de dados.", exc_info=e)

        st.session_state.store_placeholder.error(body='Ocorreu um erro no nosso servidor... \nPor favor, volte mais tarde!',
                                                 icon="🚨")
        st.stop()


def __assemble_current_customer_request_message() -> None:
    messages = st.session_state.conversation_history.messages

    customer_messages = [
        message['content'] for message in messages if message['role'] == 'user']

    if not customer_messages:
        raise ValueError(
            "Não foi possível encontrar mensagens do usuário no histórico de conversa para montar a mensagem atual do cliente.")

    st.session_state.current_customer_request = CustomerRequest.model_validate_json(
        customer_messages[-1])


def __assemble_current_assistant_response_message() -> None:
    messages = st.session_state.conversation_history.messages

    assistant_messages = [
        message['content'] for message in messages if message['role'] == 'assistant']

    if not assistant_messages:
        raise ValueError(
            "Não foi possível encontrar mensagens do assistente no histórico de conversa para montar a resposta inicial do assistente.")

    st.session_state.current_assistant_response = AssistantResponse.model_validate_json(
        assistant_messages[-1])


def __start_conversation_history() -> None:
    try:
        conversation_history = run_async_use_case_app(
            ConversationHistoryStarter().start(customer=st.session_state.customer_profile_data)
        )

        st.session_state.conversation_history = conversation_history

        if (conversation_history and conversation_history.messages):
            __assemble_current_assistant_response_message()
            __assemble_current_customer_request_message()

    except ValueError as e:
        logger.error(
            'Erro ao montar a atual requisição do usuário ou resposta do assitente com base no histórico de conversa.', exc_info=e)
        # Reinicializar a conversa para evitar que o usuário fique preso em um loop infinito de erros, já que a aplicação depende da montagem da resposta inicial do assistente para renderizar a tela principal da aplicação.

        st.session_state.conversation_history_preparation_placeholder.error(body='Ocorreu um erro no nosso servidor... \nPor favor, volte mais tarde!',
                                                                            icon="🚨")
        st.stop()

    except FailedCriticalDependencyError as e:
        logger.error(
            'Erro crítica em dependência usada para inicilaizar o histórico de conversa da aplicação.', exc_info=e)
        st.session_state.conversation_history_preparation_placeholder.error(body='Ocorreu um erro no nosso servidor... \nPor favor, volte mais tarde!',
                                                                            icon="🚨")
        st.stop()


def __submit_customer_profile_data() -> None:
    with st.status("Estamos processando as informações para te oferecer a melhor experiência possível... ", expanded=True) as status:
        st.session_state.validation_placeholder = st.empty()
        st.session_state.validation_placeholder.write(
            "Validando seus dados...")
        __validate_customer_profile_data()

        if st.session_state.customer_profile_data:
            st.session_state.store_placeholder = st.empty()
            st.session_state.store_placeholder.write("Salvando seus dados...")
            __store_customer_profile_in_db()
            st.session_state.store_placeholder.write(
                "Dados salvos com sucesso! ✅")

            st.session_state.conversation_history_preparation_placeholder = st.empty()
            st.session_state.conversation_history_preparation_placeholder.write(
                "Preparando seu histórico de conversa...")
            __start_conversation_history()
            st.session_state.conversation_history_preparation_placeholder.write(
                "Histórico de conversa pronto! ✅")

            time.sleep(1)
            status.update(label="Tudo pronto! Obrigado por fornececer seus dados! Redirecionando para a tela principal...",
                          state="complete", expanded=False)
            time.sleep(1)


def __active_customer_profile_data_submission() -> None:
    st.session_state.customer_profile_submitting = True
    st.session_state.customer_profile_payload = __get_customer_profile_payload()


@st.dialog("Por favor, preencha as informações para que possamos oferecer uma experiência personalizada para você!", width="large", dismissible=False)
def __retrieve_customer_profile_data_in_streamlit_interface() -> None:
    if st.session_state.get("customer_profile_submitting", False):
        __submit_customer_profile_data()

        st.session_state.customer_profile_submitting = False
        st.rerun()

    with st.form("customer_profile", clear_on_submit=False, enter_to_submit=False):
        __render_customer_profile_fields()

        if st.session_state.get("customer_profile_data_errors_dict", dict()):
            __print_customer_profile_data_errors()

        __, center_col, __ = st.columns([1, 1, 1])

        center_col.form_submit_button(
            "Enviar", on_click=__active_customer_profile_data_submission, width="stretch")


def get_customer_profile_data() -> None:
    if not st.session_state.get("already_checked_customer_profile_data_in_db", False):
        __retrieve_customer_profile_data_in_db()
        st.session_state.already_checked_customer_profile_data_in_db = True

    if st.session_state.customer_profile_data:
        __start_conversation_history()
    else:
        __retrieve_customer_profile_data_in_streamlit_interface()
