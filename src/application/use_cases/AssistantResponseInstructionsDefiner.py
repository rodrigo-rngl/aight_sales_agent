import json

from typing import Dict

from src.application.data_transfer_objects.CustomerRequest import CustomerRequest

from src.errors.FileImportError import FileImportError

from src.config.logger_config import setup_logger
logger = setup_logger(name="AssistantResponseInstructionsDefiner")


class AssistantResponseInstructionsDefiner:
    def __init__(self) -> None:
        self.assistant_response_instructions_path = 'src/data/sales_funnel/assistant_response_instructions_v2.json'

    def define(self, customer_request: CustomerRequest) -> Dict[str, str]:
        logger.info(
            "AssistantResponseInstructionsDefiner: Definindo instruções de resposta por estágio e intenção.")
        assistant_response_instructions = self.__load_assistant_response_instructions()

        instructions = assistant_response_instructions["instructions"]

        stage = instructions.get(customer_request.current_stage_sales_funnel)

        if customer_request.customer_intent not in stage:
            logger.warning(
                "AssistantResponseInstructionsDefiner: Intenção não mapeada para o estágio informado."
            )
            raise ValueError(
                f'A intenção "{customer_request.customer_intent}" não existe para o estágio de funil: "{customer_request.current_stage_sales_funnel}".')

        return stage[customer_request.customer_intent]

    def __load_assistant_response_instructions(self):
        try:
            with open(self.assistant_response_instructions_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.exception(
                "AssistantResponseInstructionsDefiner: Falha ao carregar o arquivo de instruções de resposta.",
                exc_info=e,
            )
            raise FileImportError(
                'Erro ao importar prompt do sistema do classficador de conteto da mensagem do cliente.') from e
