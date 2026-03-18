from src.application.data_transfer_objects.Customer import Customer

from src.errors.FailedCriticalDependencyError import FailedCriticalDependencyError

from src.exceptions.PostgreSQLCustomerRepositoryException import PostgreSQLCustomerRepositoryException
from src.exceptions.CustomerProfileDataAlreadyStorageException import CustomerProfileDataAlreadyStorageException

from src.infrastructure.db.repositories.customer_repository import CustomerRepository

from src.interface_adapters.mappers.customer_mapper import CustomerMapper

from src.config.logger_config import setup_logger
logger = setup_logger(name="CustomerProfileDataStorage")


class CustomerProfileDataStorage:
    def __init__(self) -> None:
        self.customer_repository = CustomerRepository()
        self.customer_mapper = CustomerMapper()

    async def store(self, customer: Customer) -> None:
        logger.info("CustomerProfileDataStorage: Persistindo os dados do perfil do cliente.")

        try:
            await self.customer_repository.create(customer)
        except CustomerProfileDataAlreadyStorageException:
            logger.info("CustomerProfileDataStorage: Os dados do perfil do cliente já estão persistidos.")
            return None
        except PostgreSQLCustomerRepositoryException as e:
            logger.exception(
                "CustomerProfileDataStorage: Falha ao persistir perfil do cliente no PostgreSQL.",
                exc_info=e,
            )
            raise FailedCriticalDependencyError(message='Erro crítico ao armazenar dados do cliente no banco de dados PostgreSQL.',
                                                dependency='PostgreSQL') from e

        logger.info("CustomerProfileDataStorage: Perfil do cliente persistido com sucesso.")
