from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.Customer import Customer as CustomerEntity

from src.application.data_transfer_objects.Customer import Customer as CustomerDTO

from src.exceptions.CustomerProfileNotFoundException import CustomerProfileNotFoundException
from src.exceptions.PostgreSQLCustomerRepositoryException import PostgreSQLCustomerRepositoryException
from src.exceptions.CustomerProfileDataAlreadyStorageException import CustomerProfileDataAlreadyStorageException

from src.infrastructure.db.models import Company as CompanyModel
from src.infrastructure.db.models import Customer as CustomerModel
from src.infrastructure.db.models import CompanySegment, MonthlyRevenueRange
from src.infrastructure.db.context_manager.postgresql_db_connection_handler import PostgreSQLDBConnectionHandler

from src.interface_adapters.mappers.customer_mapper import CustomerMapper

from src.config.logger_config import setup_logger
logger = setup_logger(name="CustomerRepository")


class CustomerRepository:
    def __init__(self) -> None:
        self.customer_mapper = CustomerMapper()

    async def get_by_id(self, id: UUID) -> CustomerEntity:
        try:
            logger.info(f'CustomerRepository: Buscando cliente por id "{id}".')
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                customer_model = await self.__get_by_id(
                    id, session
                )
        except SQLAlchemyError as e:
            logger.exception(
                "CustomerRepository: Falha de acesso ao PostgreSQL ao buscar cliente por id.",
                exc_info=e,
            )
            raise PostgreSQLCustomerRepositoryException(
                f'Erro ao obter dados do cliente pelo "id": "{id}" no banco de dados PostgreSQL.') from e

        if customer_model is None:
            logger.warning(
                "CustomerRepository: Cliente não encontrado para o id informado."
            )
            raise CustomerProfileNotFoundException(
                f'Dados do cliente com "id": "{id}" não existem.')

        return self.customer_mapper.model_to_entity(customer_model)

    async def get_by_email(self, email: str) -> CustomerEntity:
        try:
            logger.info(f'CustomerRepository: Buscando cliente por e-mail "{email}".')
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                customer_model = await self.__get_by_email(
                    email, session
                )

        except SQLAlchemyError as e:
            logger.exception(
                "CustomerRepository: Falha de acesso ao PostgreSQL ao buscar cliente por e-mail.",
                exc_info=e,
            )
            raise PostgreSQLCustomerRepositoryException(
                f'Erro ao obter dados do cliente pelo "id": "{id}" no banco de dados PostgreSQL.') from e

        if customer_model is None:
            logger.warning(
                "CustomerRepository: Cliente não encontrado para o e-mail informado."
            )
            raise CustomerProfileNotFoundException(
                f'Dados do cliente com "email": "{email}" não existem.')

        return self.customer_mapper.model_to_entity(customer_model)

    async def create(self, customer: CustomerDTO) -> None:
        session = None
        try:
            logger.info(
                f'CustomerRepository: Criando cadastro de cliente para e-mail "{customer.email}".'
            )
            async with PostgreSQLDBConnectionHandler() as db:
                session = db.session

                existing_customer = await self.__get_by_email(
                    customer.email, session
                )

                if existing_customer:
                    logger.warning(
                        "CustomerRepository: Cadastro já existente para o e-mail informado."
                    )
                    raise CustomerProfileDataAlreadyStorageException(
                        f'Os dados do cliente "{customer.name}" já existe no banco de dados.')

                company = customer.company
                new_company = CompanyModel(
                    name=company.company_name,
                    segment=CompanySegment(company.company_segment),
                    number_employees=company.number_employees,
                    monthly_revenue_range=MonthlyRevenueRange(
                        company.monthly_revenue_range
                    ),
                    about_description=company.about_description,
                )

                session.add(new_company)
                await session.flush()

                company_id = new_company.id

                new_customer = CustomerModel(
                    id=customer.id,
                    name=customer.name,
                    email=customer.email,
                    company_position=customer.company_position,
                    company_id=company_id,
                )
                session.add(new_customer)

                await session.commit()
                await session.refresh(new_customer)

        except SQLAlchemyError as e:
            if session:
                await session.rollback()
            logger.exception(
                "CustomerRepository: Falha ao criar cadastro de cliente no PostgreSQL.",
                exc_info=e,
            )
            raise PostgreSQLCustomerRepositoryException(
                f'Erro ao armazenar dados do cliente "{customer.name}" no banco de dados PostgreSQL.') from e

    async def __get_by_id(self, id: UUID, session: AsyncSession) -> CustomerModel | None:
        statement = (select(CustomerModel)
                     .options(selectinload(CustomerModel.company))
                     .where(CustomerModel.id == id))

        result = await session.execute(statement)
        return result.scalar_one_or_none()

    async def __get_by_email(self, email: str, session: AsyncSession) -> CustomerModel | None:
        statement = (select(CustomerModel)
                     .options(selectinload(CustomerModel.company))
                     .where(CustomerModel.email == email))

        result = await session.execute(statement)
        return result.scalar_one_or_none()
