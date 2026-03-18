from textwrap import dedent
from pathlib import Path

from typing import Dict, Any, Optional
from openai.types.responses import ResponseInputParam

from src.errors.FileImportError import FileImportError
from src.application.data_transfer_objects.Customer import Customer
from src.application.data_transfer_objects.AssistantResponse import AssistantResponse
from src.application.data_transfer_objects.CustomerMessageContextValidator import CustomerMessageContextValidator

from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.exceptions.OpenAIModeratorException import OpenAIModeratorException
from src.exceptions.CustomerMessageRejectedException import CustomerMessageRejectedException
from src.exceptions.OpenAIResponseGeneratorException import OpenAIResponseGeneratorException
from src.exceptions.FailedOpenAIResponseGenerationException import FailedOpenAIResponseGenerationException

from src.infrastructure.llm.openai_request_moderator import OpenAIRequestModerator
from src.infrastructure.llm.openai_response_generator import OpenAIResponseGenerator
from src.infrastructure.llm.parsers.ResponseInputParamParser import ResponseInputParamParser

from src.interface_adapters.mappers.customer_mapper import CustomerMapper

from src.config.logger_config import setup_logger
logger = setup_logger(name="CustomerMessageContextClassifier")


class CustomerMessageContextClassifier:
    def __init__(self) -> None:
        self.customer_mapper = CustomerMapper()
        self.response_input_parser = ResponseInputParamParser()
        self.message_context_classifier = OpenAIResponseGenerator()
        self.customer_request_message_moderator = OpenAIRequestModerator()

        self.system_prompt_path = "src/data/prompts/custom_context_classifier/system_prompt_v2.txt"

    async def classify(self, customer_request_message: str,
                       previous_customer_sales_funnel_stage: str,
                       previous_customer_intent: str,
                       previous_assistant_response_message: Optional[str],
                       model_name: str = "gpt-5-mini", max_output_tokens: int = 4600) -> CustomerMessageContextValidator:

        logger.info(
            "CustomerMessageContextClassifier: Iniciando classificação de contexto da mensagem do cliente.")

        try:
            if await self.customer_request_message_moderator.is_inappropriate_query(customer_request_message):
                raise CustomerMessageRejectedException(
                    message='A mensagem do cliente possui conteúdo indevido ou impróprio para o contexto desta aplicação.')
        except OpenAIModeratorException as e:
            logger.warning(
                "CustomerMessageContextClassifier: Falha na moderação da mensagem; seguindo com a classificação de contexto."
            )
            logger.exception(
                "CustomerMessageContextClassifier: Detalhes da falha na moderação.",
                exc_info=e,
            )
            pass

        if previous_assistant_response_message is None:
            previous_assistant_response_message = ""

        user_prompt = self.__format_user_prompt(customer_request_message=customer_request_message,
                                                previous_customer_sales_funnel_stage=previous_customer_sales_funnel_stage,
                                                previous_customer_intent=previous_customer_intent,
                                                previous_assistant_response_message=previous_assistant_response_message)

        input_data = self.__format_customer_message_context_validator_input_data(
            user_prompt=user_prompt)

        try:
            logger.info(
                "CustomerMessageContextClassifier: Solicitando validação de contexto à OpenAI.")
            customer_message_context_validator = await self.message_context_classifier.generate(input=input_data,
                                                                                                response_model=CustomerMessageContextValidator,
                                                                                                model_name=model_name,
                                                                                                max_output_tokens=max_output_tokens)
        except (OpenAIResponseGeneratorException, FailedOpenAIResponseGenerationException) as e:
            logger.exception(
                "CustomerMessageContextClassifier: Falha ao validar contexto da mensagem na OpenAI.",
                exc_info=e,
            )
            raise FailedCriticalDependencyError(message='Erro ao validar o contexto da mensage do cliente, devido a erro inesperado na API da OpenAI.',
                                                dependency='OpenAI')
        logger.info(
            "CustomerMessageContextClassifier: Validação de contexto concluída com sucesso.")

        if customer_message_context_validator.action == 'reject':
            logger.info(
                "CustomerMessageContextClassifier: Mensagem do cliente rejeitada por falta de contexto.")
            raise CustomerMessageRejectedException(
                'A mensagem da requisição do cliente não possui relação de contexto para esta aplicação.')

        if customer_message_context_validator.customer_request is not None:
            customer_message_context_validator.customer_request.customer_message = customer_request_message

        logger.info(
            "CustomerMessageContextClassifier: Mensagem do cliente classificada com sucesso.")
        return customer_message_context_validator

    def __import_system_prompt(self) -> str:
        try:
            logger.info(
                "CustomerMessageContextClassifier: Importando prompt do sistema para classificador de contexto.")
            system_prompt = Path(
                self.system_prompt_path).read_text(encoding="utf-8")

        except Exception as e:
            logger.exception(
                "CustomerMessageContextClassifier: Falha ao importar prompt de sistema do classificador de contexto.",
                exc_info=e,
            )
            raise FileImportError(
                'Erro a importar prompt do sistema do classficador de conteto da mensagem do cliente.') from e

        return system_prompt

    def __format_customer_message_context_validator_input_data(self, user_prompt: str) -> ResponseInputParam:
        system_prompt = self.__import_system_prompt()
        system_input = self.response_input_parser.parse(
            role='system', text=system_prompt)

        user_input = self.response_input_parser.parse(
            role='user', text=user_prompt)

        return system_input + user_input

    @classmethod
    def __format_user_prompt(cls, customer_request_message: str, previous_customer_sales_funnel_stage: str, previous_customer_intent: str, previous_assistant_response_message: str) -> str:
        user_prompt = dedent(f"""
**Mensagem do Cliente**
{customer_request_message}
            
**Etapa do Funil de Venda do Turno Anteiror**: {previous_customer_sales_funnel_stage}
**Intenção do Usuário no Turno Anterior**: {previous_customer_intent}
**Mensagem do Chatbot no Turno Anteriror**: 
{previous_assistant_response_message}
        """)

        return user_prompt
