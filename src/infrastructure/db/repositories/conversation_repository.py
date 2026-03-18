from uuid import UUID
from sqlalchemy import select, update
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError

from typing import Literal

from src.domain.entities.Conversation import Conversation as ConversationEntity

from src.exceptions.ConversationHistoryNotFoundException import ConversationHistoryNotFoundException
from src.exceptions.PostgreSQLCoversationRepositoryException import PostgreSQLCoversationRepositoryException

from src.infrastructure.db.models import Customer as CustomerModel
from src.infrastructure.db.models import Conversation as ConversationModel
from src.infrastructure.db.context_manager.postgresql_db_connection_handler import PostgreSQLDBConnectionHandler

from src.interface_adapters.mappers.conversation_mapper import ConversationMapper

from src.config.logger_config import setup_logger
logger = setup_logger(name="ConversationRepository")


class ConversationRepository:
    def __init__(self) -> None:
        self.conversation_mapper = ConversationMapper()

    async def get_by_customer_id(self, customer_id: UUID) -> ConversationEntity:
        try:
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                statement = (
                    select(ConversationModel)
                    .where(ConversationModel.customer_id == customer_id)
                    .order_by(ConversationModel.updated_at.desc())
                    .limit(1)
                )

                result = await session.execute(statement)
                conversation_model = result.scalar_one_or_none()

        except SQLAlchemyError as e:
            raise PostgreSQLCoversationRepositoryException(
                f'Exceção ao obter dados do histórico de conversa do cliente de "customer_id": "{customer_id}", no banco de dados PostgreSQL.') from e

        if conversation_model is None:
            raise ConversationHistoryNotFoundException(
                f'Dados do histórico de conversa do cliente de "id": "{customer_id}", não existem.')

        return self.conversation_mapper.model_to_entity(conversation_model)

    async def get_last_by_customer_email(self, email: str) -> ConversationEntity:
        try:
            logger.info(
                f"ConversationRepository: Buscando último histórico de conversa por e-mail '{email}'."
            )
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                statement = (
                    select(ConversationModel)
                    .join(CustomerModel, ConversationModel.customer_id == CustomerModel.id)
                    .where(CustomerModel.email == email)
                    .order_by(ConversationModel.updated_at.desc())
                    .limit(1)
                )

                result = await session.execute(statement)
                conversation_model = result.scalar_one_or_none()

        except SQLAlchemyError as e:
            logger.exception(
                "ConversationRepository: Falha de acesso ao PostgreSQL ao buscar histórico por e-mail.",
                exc_info=e,
            )
            raise PostgreSQLCoversationRepositoryException(
                f'Exceção ao obter dados do histórico de conversa do cliente de "email": "{email}", no banco de dados PostgreSQL.') from e

        if conversation_model is None:
            logger.warning(
                "ConversationRepository: Nenhum histórico de conversa encontrado para o e-mail informado."
            )
            raise ConversationHistoryNotFoundException(
                f'Dados do histórico de conversa do cliente de "email": "{email}", não existem.')

        return self.conversation_mapper.model_to_entity(conversation_model)

    async def create(self, conversation_id: str, customer_id: UUID) -> None:
        session = None
        try:
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                conversation_model = ConversationModel(
                    id=conversation_id,
                    customer_id=customer_id,
                )
                session.add(conversation_model)

                await session.commit()
                await session.refresh(conversation_model)

        except SQLAlchemyError as e:
            if session:
                await session.rollback()
            raise PostgreSQLCoversationRepositoryException(
                f'Exceção ao criar histórico de conversa do cliente no banco de dados PostgreSQL.') from e

    async def update(self, conversation_id: str,
                     status: Literal['OPEN', 'CLOSED'],
                     current_stage_sales_funnel: Literal['NEW_CUSTOMER',
                                                         'CUSTOMER_QUALIFICATION',
                                                         'SUBMISSION_OF_PROPOSAL',
                                                         'CUSTOMER_WON', 'CUSTOMER_LOST']
                     ) -> None:
        session = None
        try:
            logger.info(
                f"ConversationRepository: Atualizando histórico '{conversation_id}' no banco de dados."
            )
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                statement = (
                    update(ConversationModel)
                    .where(ConversationModel.id == conversation_id)
                    .values(
                        status=status,
                        current_stage_sales_funnel=current_stage_sales_funnel,
                        updated_at=datetime.now(timezone.utc),
                    )
                )

                await session.execute(statement)
                await session.commit()

        except SQLAlchemyError as e:
            if session:
                await session.rollback()
            logger.exception(
                "ConversationRepository: Falha ao atualizar histórico de conversa no PostgreSQL.",
                exc_info=e,
            )
            raise PostgreSQLCoversationRepositoryException(
                f'Exceção ao atualizar o status do histórico de conversa do cliente no banco de dados PostgreSQL.') from e
