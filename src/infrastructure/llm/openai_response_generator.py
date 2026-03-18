from pydantic import BaseModel

from typing import Optional, Type, TypeVar
from openai.types.responses import ResponseInputParam

from src.exceptions.OpenAIResponseGeneratorException import OpenAIResponseGeneratorException
from src.exceptions.FailedOpenAIResponseGenerationException import FailedOpenAIResponseGenerationException

from src.infrastructure.llm.context_manager.openai_api_connection_handler import OpenAIAPIConnectionHandler

from src.config.logger_config import setup_logger
logger = setup_logger(name="OpenAIResponseGenerator")


BaseModelType = TypeVar("BaseModelType", bound=BaseModel)


class OpenAIResponseGenerator:
    async def generate(self,
                       input: str | ResponseInputParam,
                       response_model: Type[BaseModelType],
                       model_name: str = "gpt-5-mini",
                       conversation_id: Optional[str] = None,
                       max_output_tokens: int = 4600
                       ) -> BaseModelType:

        try:
            async with OpenAIAPIConnectionHandler() as openai:
                logger.info(
                    "OpenAIResponseGenerator: Enviando requisição para API da OpenAI.")

                response = await openai.client.responses.parse(
                    model=model_name,
                    input=input,
                    text_format=response_model,
                    conversation=conversation_id,
                    max_output_tokens=max_output_tokens
                )
        except Exception as e:
            logger.exception(
                "OpenAIResponseGenerator: Falha ao chamar a API de responses da OpenAI.",
                exc_info=e,
            )
            raise OpenAIResponseGeneratorException(
                message='Erro ao gerar resposta estruturada pela OpenAI.') from e

        generated_reponse_model = response.output_parsed
        if generated_reponse_model is None:
            logger.error(
                "OpenAIResponseGenerator: A OpenAI retornou resposta sem payload estruturado válido."
            )
            raise FailedOpenAIResponseGenerationException(
                'O modelo de resposta esperado é inválido ou não foi gerado corretamente.')

        logger.info(
            "OpenAIResponseGenerator: Resposta estruturada da OpenAI obtida com sucesso.")
        return generated_reponse_model
