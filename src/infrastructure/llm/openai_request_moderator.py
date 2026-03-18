from src.exceptions.OpenAIModeratorException import OpenAIModeratorException

from src.infrastructure.llm.context_manager.openai_api_connection_handler import OpenAIAPIConnectionHandler

from src.config.logger_config import setup_logger
logger = setup_logger(name="IncomingRequestHandler")


class OpenAIRequestModerator:
    async def is_inappropriate_query(self, request: str) -> bool:
        try:
            logger.info("OpenAIRequestModerator: Enviando requisição para moderação de conteúdo.")
            async with OpenAIAPIConnectionHandler() as openai:
                query_moderation = await openai.client.moderations.create(model="omni-moderation-latest", input=request)

        except Exception as e:
            logger.exception(
                "OpenAIRequestModerator: Falha inesperada durante moderação de conteúdo.",
                exc_info=e,
            )
            raise OpenAIModeratorException(
                'Exceção inesperada no repositório de histórico de conversa da OpenAI.') from e

        return query_moderation.results[0].flagged
