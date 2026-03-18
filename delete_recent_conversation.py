import asyncio
import os
from pathlib import Path
from sqlalchemy import select, delete
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

from src.exceptions.PostgreSQLCoversationRepositoryException import PostgreSQLCoversationRepositoryException

from src.infrastructure.db.models import Conversation as ConversationModel
from src.infrastructure.db.context_manager.postgresql_db_connection_handler import PostgreSQLDBConnectionHandler


load_dotenv(".env.host", override=True)


async def delete_recent_conversation(customer_id: str) -> None:
    session = None
    try:
        async with PostgreSQLDBConnectionHandler() as db:
            session = db.session

            subq = (
                select(ConversationModel.id)
                .where(ConversationModel.customer_id == customer_id)
                .order_by(ConversationModel.updated_at.desc())
                .limit(1)
                .scalar_subquery()
            )

            statement = delete(ConversationModel).where(
                ConversationModel.id == subq)
            await session.execute(statement)
            await session.commit()

    except SQLAlchemyError as e:
        if session:
            await session.rollback()
        raise PostgreSQLCoversationRepositoryException(
            f'Exceção ao excluir a conversa mais recente do cliente de "customer_id": "{customer_id}", no banco de dados PostgreSQL.') from e


asyncio.run(delete_recent_conversation(
    customer_id=""))
