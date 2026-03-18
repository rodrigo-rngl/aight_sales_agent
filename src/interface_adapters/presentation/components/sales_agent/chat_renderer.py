import streamlit as st
from textwrap import dedent
from pydantic import ValidationError

from src.application.data_transfer_objects.CustomerRequest import CustomerRequest
from src.application.data_transfer_objects.AssistantResponse import AssistantResponse


from src.interface_adapters.presentation.components.error_dialog_box import show_error_dialog_box
from src.interface_adapters.presentation.services.sales_agent.request_factory import CurrentStageSalesFunnel

from src.config.logger_config import setup_logger
logger = setup_logger(name="sales_agent_chat_renderer")

SEE_EXAMPLE_MESSAGE = (
    "Abaixo está um exemplo de como é estruturado o nosso Diagnóstico de Maturidade Digital!"
)


def get_interface_interaction_instructions(sales_funnel_stage: str) -> str | None:
    instructions_by_stage = {
        "NEW_CUSTOMER": dedent("""
Se você desejar relatar sobre as dores/problemas que enfrenta no seu negócio:

1. Pressione o botão: "☝🏼 Quero responder às perguntas!" e responda um questionário rápido para que possamos absorver corretamente a situação que se encontra a digitalização do seu negócio.
2. Se preferir, clique no botão de um problema comum:
   - 📊 Meus sistemas não se integram...
   - 📉 Falta dados para decisão...
   - 🔄 Muito retrabalho manual...
3. Ou escreva livremente aqui no chat.

Se quiser saber mais sobre a Aight ou sobre o Diagnóstico antes de prosseguir, escolha uma opção:

- 🏢 Conhecer a Aight
- 🔍 Conhecer Diagnóstico de Maturidade Digital
- Fique à vontade para perguntar pelo chat também.
        """).strip(),
        "CUSTOMER_QUALIFICATION": dedent("""
Agora, se assim quiser, você pode saber o preço do Diagnóstico ou ver um exemplo do entregável por um destes caminhos:

- 💰 Qual o valor do diagnóstico?
- 📄 Quero ver um exemplo do DMD!
- Escreva livremente aqui no chat.

Se quiser saber mais sobre a Aight ou sobre o Diagnóstico antes de prosseguir, escolha uma opção:

- 🏢 Conhecer a Aight
- 🔍 Conhecer Diagnóstico de Maturidade Digital
- Fique à vontade para perguntar pelo chat também.
        """).strip(),
        "SUBMISSION_OF_PROPOSAL": dedent("""
Para finalizar, você pode decidir continuar ou paralisar o processo de contratação do Diagnóstico por estes caminhos:

- ✅ Quero contratar!
- ❌ Por agora não. Obrigado!
- 🤔 Ainda estou avaliando...
- 🔜 Contratarei mais tarde!
- Manifestação livre pelo chat.

Se as informações ainda não foram suficientes, você pode solicitar uma proposta comercial resumida (preço, prazos e próximos passos), ver um exemplo do Diagnóstico de Maturidade ou agendar uma reunião com a nossa equipe:

- 📝 Gerar proposta resumida!
- 📄 Quero ver um exemplo do DMD!
- 📅 Agendar uma conversa conosco!
- Solicite livremente aqui no chat.
        """).strip(),
    }

    return instructions_by_stage.get(sales_funnel_stage)


def post_customer_message() -> None:
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(
            st.session_state.current_customer_request.customer_message
            if st.session_state.get("customer_request_message", None) is None
            else st.session_state.customer_request_message
        )


def show_interation_suggestion(stage_sales_funnel: CurrentStageSalesFunnel) -> None:
    with st.expander("ℹ️ Como prosseguir agora?"):
        interaction_instructions = get_interface_interaction_instructions(
            stage_sales_funnel)

        if interaction_instructions:
            st.markdown(interaction_instructions)


def post_assistant_response() -> None:
    with st.chat_message("assistant", avatar="src/data/img/aight_logo.png"):
        st.markdown(
            st.session_state.current_assistant_response.assistant_message)

        if st.session_state.current_customer_request.customer_intent == "SEE_EXAMPLE":
            st.pdf(data="src/data/pdf/dmd_aight_example.pdf")

        show_interation_suggestion(
            st.session_state.current_customer_request.current_stage_sales_funnel)


def show_conversation_history_messages() -> None:
    customer_request = None

    for message_dict in st.session_state.conversation_history.messages:
        role = message_dict["role"]
        content = message_dict["content"]

        try:
            if role == "user":
                customer_request = CustomerRequest.model_validate_json(content)

                with st.chat_message("user", avatar="🧑‍💻"):
                    st.markdown(customer_request.customer_message)

                continue

            if role == "assistant":
                assistant_response = AssistantResponse.model_validate_json(
                    content)
                with st.chat_message("assistant", avatar="src/data/img/aight_logo.png"):
                    st.markdown(assistant_response.assistant_message)

                    if assistant_response.assistant_message == SEE_EXAMPLE_MESSAGE:
                        st.pdf(data="src/data/pdf/dmd_aight_example.pdf")

                    if customer_request:
                        show_interation_suggestion(
                            customer_request.current_stage_sales_funnel)

                continue
        except ValidationError as e:
            logger.error(
                "Erro de validação ao printar as mensagens do histórico de conversa.",
                exc_info=e,
            )
            show_error_dialog_box()
