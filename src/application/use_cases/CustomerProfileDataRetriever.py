from src.application.data_transfer_objects.Customer import Customer

from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.exceptions.CustomerProfileNotFoundException import CustomerProfileNotFoundException
from src.exceptions.PostgreSQLCustomerRepositoryException import PostgreSQLCustomerRepositoryException

from src.infrastructure.db.repositories.customer_repository import CustomerRepository

from src.interface_adapters.mappers.customer_mapper import CustomerMapper

from src.config.logger_config import setup_logger
logger = setup_logger(name="CustomerProfileDataRetriever")


class CustomerProfileDataRetriever:
    def __init__(self) -> None:
        self.customer_repository = CustomerRepository()
        self.customer_mapper = CustomerMapper()

    async def retrieve(self, email: str) -> Customer | None:
        logger.info("CustomerProfileDataRetriever: Recuperando perfil do cliente.")

        try:
            customer_entity = await self.customer_repository.get_by_email(email)
        except CustomerProfileNotFoundException:
            logger.info("CustomerProfileDataRetriever: O perfil do cliente não foi encontrado.")
            return None
        except PostgreSQLCustomerRepositoryException as e:
            logger.exception(
                "CustomerProfileDataRetriever: Falha ao recuperar dados do perfil no PostgreSQL.",
                exc_info=e,
            )
            raise FailedCriticalDependencyError(
                message='Erro ao recuperar os dados do cliente no banco de dados.',
                dependency='PostgrSQL'
            ) from e

        logger.info("CustomerProfileDataRetriever: Perfil do cliente recuperado com sucesso.")
        return self.customer_mapper.entity_to_dto(customer_entity)
