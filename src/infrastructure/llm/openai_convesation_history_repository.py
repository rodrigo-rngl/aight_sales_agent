from typing import Optional, Any, Dict, List, Literal

from openai import BadRequestError, NotFoundError
from openai.types.responses import ResponseInputParam
from openai.types.conversations import ConversationItem

from src.exceptions.OpenAIConversationHistoryRespositoryException import OpenAIConversationHistoryRespositoryException
from src.exceptions.ConversationHistoryNotFoundException import ConversationHistoryNotFoundException
from src.exceptions.InvalidConversationHistoryRequestException import InvalidConversationHistoryRequestException

from src.infrastructure.llm.context_manager.openai_api_connection_handler import OpenAIAPIConnectionHandler

from src.config.logger_config import setup_logger
logger = setup_logger(name="OpenAIConversationHistoryRepository")


class OpenAIConversationHistoryRepository:
    async def create_conversation_history(self, metadata: Optional[Dict[str, Any]] = None) -> str:
        try:
            logger.info("OpenAIConversationHistoryRepository: Criando histórico de conversa na OpenAI.")
            async with OpenAIAPIConnectionHandler() as openai:
                conversation = await openai.client.conversations.create(
                    metadata=metadata)

            return conversation.id

        except Exception as e:
            logger.exception(
                "OpenAIConversationHistoryRepository: Falha inesperada ao criar histórico de conversa.",
                exc_info=e,
            )
            raise OpenAIConversationHistoryRespositoryException(
                'Erro inesperado no repositório de histórico de conversa da OpenAI.') from e

    async def get_conversation_history_messages(self, conversation_id: str, n_messages: Literal['first', 'last', 'all'] = 'all') -> List[ConversationItem]:
        limit = 1
        order = 'asc'
        if n_messages == 'last':
            order = 'desc'
        if n_messages == 'all':
            limit = 100

        try:
            logger.info(
                "OpenAIConversationHistoryRepository: Buscando mensagens do histórico de conversa na OpenAI."
            )
            async with OpenAIAPIConnectionHandler() as openai:
                resp = await openai.client.conversations.items.list(conversation_id, limit=limit, order=order)

            return resp.data

        except NotFoundError as e:
            logger.warning(
                "OpenAIConversationHistoryRepository: Histórico de conversa não encontrado na OpenAI."
            )
            raise ConversationHistoryNotFoundException(
                f'Histório de conversa com "conversation_id": "{conversation_id}" não existe!') from e

        except BadRequestError as e:
            logger.error(
                "OpenAIConversationHistoryRepository: Requisição inválida ao buscar mensagens do histórico."
            )
            raise InvalidConversationHistoryRequestException(
                f'Requisição realizada à API da OpenAI é inválida.') from e

        except Exception as e:
            logger.exception(
                "OpenAIConversationHistoryRepository: Falha inesperada ao buscar mensagens do histórico.",
                exc_info=e,
            )
            raise OpenAIConversationHistoryRespositoryException(
                'Exceção inesperada no repositório de histórico de conversa da OpenAI.') from e

    async def store_conversation_history_messages(self, conversation_id: str, message: ResponseInputParam) -> None:
        try:
            async with OpenAIAPIConnectionHandler() as openai:
                await openai.client.conversations.items.create(
                    conversation_id=conversation_id,
                    items=message
                )

        except NotFoundError as e:
            raise ConversationHistoryNotFoundException(
                f'Histório de conversa com "conversation_id": "{conversation_id}" não existe!') from e

        except BadRequestError as e:
            raise InvalidConversationHistoryRequestException(
                f'Não foi possível armazenar mensagem ao histórico de conversa, devido a problema de requisição inválida!') from e

        except Exception as e:
            raise OpenAIConversationHistoryRespositoryException(
                'Exceção inesperada no repositório de histórico de conversa da OpenAI.') from e
