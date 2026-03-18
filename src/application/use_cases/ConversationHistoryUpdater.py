from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.exceptions.PostgreSQLCoversationRepositoryException import PostgreSQLCoversationRepositoryException

from src.application.data_transfer_objects.ConversationUpdaterInput import ConversationUpdaterInput

from src.infrastructure.db.repositories.conversation_repository import ConversationRepository
from src.infrastructure.llm.openai_convesation_history_repository import OpenAIConversationHistoryRepository
from src.infrastructure.llm.parsers.ResponseInputParamParser import ResponseInputParamParser

from src.config.logger_config import setup_logger
logger = setup_logger(name="ConversationHistoryStorage")


class ConversationHistoryUpdater:
    def __init__(self) -> None:
        self.conversation_repository = ConversationRepository()

    async def update(self, conversation_updater_input: ConversationUpdaterInput) -> None:
        try:
            logger.info(
                "ConversationHistoryUpdater: Atualizando status do histórico de conversa no banco de dados.")
            await self.conversation_repository.update(
                conversation_id=conversation_updater_input.conversation_id,
                status=conversation_updater_input.conversation_status,
                current_stage_sales_funnel=conversation_updater_input.current_stage_sales_funnel
            )
        except PostgreSQLCoversationRepositoryException as e:
            logger.exception(
                "ConversationHistoryUpdater: Falha ao atualizar histórico de conversa no PostgreSQL.",
                exc_info=e,
            )
            raise FailedCriticalDependencyError(message='Erro ao armazenar messagens no repositório de histórico de conversas do PostgreSQL.',
                                                dependency='PostgreSQL') from e

        logger.info(
            "ConversationHistoryUpdater: Histórico de conversa armazenado e registro atualizado com sucesso."
        )
