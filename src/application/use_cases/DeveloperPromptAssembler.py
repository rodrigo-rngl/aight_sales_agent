from pathlib import Path
from string import Template

from typing import Dict

from src.application.data_transfer_objects.CustomerRequest import CustomerRequest

from src.application.use_cases.AssistantResponseInstructionsDefiner import AssistantResponseInstructionsDefiner

from src.errors.FileImportError import FileImportError

from src.config.logger_config import setup_logger
logger = setup_logger(name="DeveloperPromptAssembler")


class DeveloperPromptAssembler:
    def __init__(self) -> None:
        self.assistant_response_instructions_definer = AssistantResponseInstructionsDefiner()
        self.user_prompt_path = 'src/data/prompts/sales_agent/developer_prompt_v1.txt'

    def assemble(self, customer_request: CustomerRequest, additional_context: str = "") -> str:
        logger.info(
            "DeveloperPromptAssembler: Definindo instruções da resposta do assistente...")
        assistant_response_instructions = self.assistant_response_instructions_definer.define(
            customer_request)

        logger.info(
            "DeveloperPromptAssembler: Montando prompt de developer para geração de resposta.")
        user_prompt_template = self.__import_user_prompt_template()

        template = Template(user_prompt_template)
        return template.substitute(
            current_stage_sales_funnel=customer_request.current_stage_sales_funnel,
            customer_intent=assistant_response_instructions.get(
                'customer_intention', assistant_response_instructions.get('intention', '')),
            assistant_response_action=assistant_response_instructions.get(
                'action'),
            assistant_response_goal=assistant_response_instructions.get(
                'goal'),
            assistant_response_observations=assistant_response_instructions.get(
                'observations', 'Sem observações adicionais.'),
            additional_context=additional_context)

    def __import_user_prompt_template(self) -> str:
        try:
            return Path(self.user_prompt_path).read_text(encoding='utf-8')

        except Exception as e:
            logger.exception(
                "DeveloperPromptAssembler: Falha ao importar template de prompt de developer.",
                exc_info=e,
            )
            raise FileImportError(
                'Erro a importar prompt do sistema do gerador de resposta do agente de vendas.') from e
