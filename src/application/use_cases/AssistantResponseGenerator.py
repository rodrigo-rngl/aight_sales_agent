from pathlib import Path

from openai.types.responses import ResponseInputParam

from src.errors.FileImportError import FileImportError
from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.application.data_transfer_objects.CustomerRequest import CustomerRequest
from src.application.data_transfer_objects.AssistantResponse import AssistantResponse
from src.application.use_cases.DeveloperPromptAssembler import DeveloperPromptAssembler
from src.application.use_cases.ContextRetrieverForAssistantResponse import ContextRetrieverForAssistantResponse

from src.infrastructure.llm.parsers.ResponseInputParamParser import ResponseInputParamParser
from src.infrastructure.llm.openai_response_generator import OpenAIResponseGenerator

from src.config.logger_config import setup_logger
logger = setup_logger(name="AssistantResposneGenerator")


class AssistantResponseGenerator:
    def __init__(self, context_retriever_for_assistant_response: ContextRetrieverForAssistantResponse) -> None:
        self.context_retriever_for_assistant_response = context_retriever_for_assistant_response
        self.developer_prompt_assembler = DeveloperPromptAssembler()
        self.response_input_param_parser = ResponseInputParamParser()
        self.response_generator = OpenAIResponseGenerator()

        self.system_prompt_path = "src/data/prompts/sales_agent/system_prompt_v2.txt"

    async def generate_response(self, customer_request: CustomerRequest, conversation_id: str, first_generation: bool = False) -> AssistantResponse:
        logger.info(
            "AssistantResponseGenerator: Gerando resposta do assistente...")

        if (customer_request.needs_retrieval in ["Diagnóstico de Maturidade Digital", "Aight"]):
            logger.info(
                "AssistantResponseGenerator: Recuperação de contexto habilitada para a requisição.")
            context_documents = await self.context_retriever_for_assistant_response.retrieve(
                needs_retrieval=customer_request.needs_retrieval,
                customer_message=customer_request.customer_message
            )
            context_documents = "Sem contexto adicional" if context_documents is None else context_documents
        else:
            logger.info(
                "AssistantResponseGenerator: Recuperação de contexto desabilitada para a requisição.")
            context_documents = "Sem contexto adicional"

        developer_prompt = self.developer_prompt_assembler.assemble(customer_request=customer_request,
                                                                    additional_context=context_documents)

        if first_generation:
            logger.info(
                "AssistantResponseGenerator: Montando input inicial com prompt de sistema.")
            input_data = self.__assemble_initial_input_for_assistant_response(
                developer_prompt=developer_prompt,
                user_prompt=f"{customer_request.model_dump_json()}")
        else:
            developer_input_param = self.response_input_param_parser.parse(
                role='developer', text=developer_prompt)

            user_input_param = self.response_input_param_parser.parse(
                role='user', text=f"{customer_request.model_dump_json()}")

            input_data = developer_input_param + user_input_param

        try:
            assistant_response = await self.response_generator.generate(input=input_data,
                                                                        response_model=AssistantResponse,
                                                                        conversation_id=conversation_id)
        except Exception as e:
            logger.exception(
                "AssistantResponseGenerator: Falha ao gerar resposta do assistente via OpenAI.",
                exc_info=e,
            )
            raise FailedCriticalDependencyError(
                'Erro ao gerar resposta do assistente através da API da OpenAI.') from e

        return assistant_response

    def __import_system_prompt(self) -> str:
        try:
            system_prompt = Path(
                self.system_prompt_path).read_text(encoding="utf-8")

        except Exception as e:
            logger.exception(
                "AssistantResponseGenerator: Falha ao importar o prompt de sistema.",
                exc_info=e,
            )
            raise FileImportError(
                'Erro a importar prompt do sistema do gerador de resposta do agente de vendas.') from e

        return system_prompt

    def __assemble_initial_input_for_assistant_response(self, developer_prompt: str, user_prompt: str) -> ResponseInputParam:
        system_prompt = self.__import_system_prompt()
        system_input_param = self.response_input_param_parser.parse(
            role='system', text=system_prompt)

        developer_input_param = self.response_input_param_parser.parse(
            role='developer', text=developer_prompt)

        user_input_param = self.response_input_param_parser.parse(
            role='user', text=user_prompt)

        return system_input_param + developer_input_param + user_input_param
