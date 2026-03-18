from typing import Dict, List

from src.application.data_transfer_objects.Customer import Customer
from src.application.data_transfer_objects.Conversation import Conversation

from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.exceptions.ConversationHistoryNotFoundException import ConversationHistoryNotFoundException
from src.exceptions.CustomerProfileNotFoundException import CustomerProfileNotFoundException
from src.exceptions.ConversationHistoryNotFoundException import ConversationHistoryNotFoundException
from src.exceptions.PostgreSQLCustomerRepositoryException import PostgreSQLCustomerRepositoryException
from src.exceptions.PostgreSQLCoversationRepositoryException import PostgreSQLCoversationRepositoryException
from src.exceptions.InvalidConversationHistoryRequestException import InvalidConversationHistoryRequestException
from src.exceptions.OpenAIConversationHistoryRespositoryException import OpenAIConversationHistoryRespositoryException

from src.infrastructure.db.repositories.customer_repository import CustomerRepository
from src.infrastructure.db.repositories.conversation_repository import ConversationRepository
from src.infrastructure.llm.parsers.ConversationItemsParser import ConversationItemsParser
from src.infrastructure.llm.openai_convesation_history_repository import OpenAIConversationHistoryRepository

from src.interface_adapters.mappers.customer_mapper import CustomerMapper

from src.config.logger_config import setup_logger
logger = setup_logger(name="ConversationHistoryStarter")


class ConversationHistoryStarter:
    def __init__(self) -> None:
        self.conversation_repository = ConversationRepository()
        self.customer_repository = CustomerRepository()
        self.openai_conversation_history_repository = OpenAIConversationHistoryRepository()
        self.conversation_messages_parser = ConversationItemsParser()
        self.customer_mapper = CustomerMapper()

    async def start(self, customer: Customer) -> Conversation:
        logger.info(
            f"ConversationHistoryStarter: Iniciando o histórico de conversa do cliente {customer.name}.")

        try:
            logger.info(
                "ConversationHistoryStarter: Recuperando histórico de conversa existente mais recente do cliente.")
            conversation_entity = await self.conversation_repository.get_last_by_customer_email(
                customer.email
            )
        except ConversationHistoryNotFoundException:
            logger.info(
                "ConversationHistoryStarter: Nenhum histórico de conversa foi encontrado para o cliente.")
            return await self.__create_conversation_history(
                customer=customer
            )
        except PostgreSQLCoversationRepositoryException as e:
            raise FailedCriticalDependencyError(message='Erro ao obter histórico de conversa no banco de dados.',
                                                dependency='PostgreSQL') from e

        logger.info(
            "ConversationHistoryStarter: Histórico de conversa existente mais recente do cliente foi recuperado com sucesso.")

        if conversation_entity.status == "CLOSED":
            logger.info(
                "ConversationHistoryStarter: O histórico de conversa mais recente do cliente já está fechado.")
            return await self.__create_conversation_history(
                customer=customer
            )

        logger.info(
            "ConversationHistoryStarter: Recuperando as mensagens do histórico de conversa do cliente.")
        parsed_items = await self.__get_conversation_history_messages(
            conversation_id=conversation_entity.id
        )
        logger.info(
            "ConversationHistoryStarter: Mensagens do histórico de conversa recuperadas com sucesso.")

        logger.info("ConversationHistoryStarter: Histórico de conversa iniciado com sucesso.")
        return Conversation(
            id=conversation_entity.id,
            messages=parsed_items,
            status=conversation_entity.status,
            current_stage_sales_funnel=conversation_entity.current_stage_sales_funnel,
            created_at=conversation_entity.created_at,
            updated_at=conversation_entity.updated_at
        )

    async def __create_conversation_history(self, customer: Customer) -> Conversation:
        logger.info("ConversationHistoryStarter: Criando novo histórico de conversa para o cliente.")
        try:
            logger.info(
                "ConversationHistoryStarter: Buscando cadastro do cliente para utilizar como metadados do histórico de conversa.")
            customer_entity = await self.customer_repository.get_by_id(id=customer.id)
            metadata = self.customer_mapper.entity_to_str_dict(
                entity=customer_entity
            )
        except CustomerProfileNotFoundException:
            logger.info(
                "ConversationHistoryStarter: Cadastro do cliente não encontrado. Criando novo cadastro.")
            await self.customer_repository.create(customer=customer)
            metadata = self.customer_mapper.dto_to_str_dict(
                dto=customer)
        except PostgreSQLCustomerRepositoryException as e:
            raise FailedCriticalDependencyError(message='Erro ao criar registro de histórico de conversa no banco de dados PostreSQL.',
                                                dependency='PostgreSQL') from e
        logger.info(
            "ConversationHistoryStarter: Cadastro do cliente encontrado para ser utilizado como metadados do histórico de conversa da OpenAI.")

        del metadata['id']
        del metadata['email']
        del metadata['company_about_description']

        try:
            logger.info("ConversationHistoryStarter: Criando histórico de conversa na OpenAI.")
            conversation_id = await self.openai_conversation_history_repository.create_conversation_history(
                metadata=metadata
            )
            logger.info("ConversationHistoryStarter: Histórico de conversa da OpenAI criado com sucesso.")

            logger.info(
                "ConversationHistoryStarter: Registrando histórico de conversa no banco de dados.")
            await self.conversation_repository.create(
                conversation_id=conversation_id,
                customer_id=customer.id,
            )
            logger.info(
                "ConversationHistoryStarter: Histórico de conversa registrado com sucesso no banco de dados.")
        except OpenAIConversationHistoryRespositoryException as e:
            raise FailedCriticalDependencyError(message='Erro ao criar histórico de conversa na OpenAI.',
                                                dependency='OpenAI') from e
        except PostgreSQLCoversationRepositoryException as e:
            raise FailedCriticalDependencyError(message='Erro ao criar registro de histórico de conversa no banco de dados PostreSQL.',
                                                dependency='PostgreSQL') from e

        logger.info("ConversationHistoryStarter: Histórico de conversa criado com sucesso.")
        return Conversation(id=conversation_id, status="OPEN", current_stage_sales_funnel='NEW_CUSTOMER')

    async def __get_conversation_history_messages(self, conversation_id: str) -> List[Dict[str, str]]:
        try:
            logger.info(
                "ConversationHistoryStarter: Buscando mensagens do histórico de conversa na OpenAI.")
            messages = await self.openai_conversation_history_repository.get_conversation_history_messages(
                conversation_id=str(conversation_id)
            )

            logger.info(
                "ConversationHistoryStarter: Mensagens do histórico de conversa obtidas com sucesso da API da OpenAI.")
            return self.conversation_messages_parser.parse(messages)
        except InvalidConversationHistoryRequestException as e:
            raise FailedCriticalDependencyError(message='Erro ao obter messagens do histórico de conversas da OpenAI.',
                                                dependency='OpenAI') from e
        except Exception as e:
            logger.exception(
                "ConversationHistoryStarter: Não foi possível obter alguma mensagem do histórico de conversa da OpenAI. Será retornada uma lista vazia.",
                exc_info=e,
            )
            return []
