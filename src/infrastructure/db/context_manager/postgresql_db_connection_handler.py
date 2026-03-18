import os

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.infrastructure.db.models import Base
from src.exceptions.InvalidDatabaseConnectionEnvironmentVariablesException import InvalidDatabaseConnectionEnvironmentVariablesException
from src.exceptions.FailedDatabaseSessionCreationException import FailedDatabaseSessionCreationException
from src.exceptions.FailedDatabaseTableCreationException import FailedDatabaseTableCreationException

from src.config.logger_config import setup_logger
logger = setup_logger(name="PostgreSQLDBConnectionHandler")


class PostgreSQLDBConnectionHandler:
    def __init__(self) -> None:
        self.__USER = os.getenv("POSTGRES_USER")
        self.__PASSWORD = os.getenv("POSTGRES_PASSWORD")
        self.__HOST = os.getenv("POSTGRES_HOST", "localhost")
        self.__PORT = os.getenv("POSTGRES_PORT", "5432")
        self.__DB_NAME = os.getenv("POSTGRES_DB")
        self.__validate_required_variables()

        self.__connection_string = (
            f"postgresql+psycopg://{self.__USER}:{self.__PASSWORD}"
            f"@{self.__HOST}:{self.__PORT}/{self.__DB_NAME}"
        )

        self.__async_engine: AsyncEngine = create_async_engine(
            self.__connection_string
        )
        self.__session_factory = async_sessionmaker(
            self.__async_engine, expire_on_commit=False
        )
        self.session: AsyncSession = self.__create_session()

    def __validate_required_variables(self) -> None:
        missing_variables = [
            name for name, value in {
                "POSTGRES_USER": self.__USER,
                "POSTGRES_PASSWORD": self.__PASSWORD,
                "POSTGRES_DB": self.__DB_NAME,
            }.items() if not value
        ]

        if missing_variables:
            formatted_missing_vars = ", ".join(missing_variables)
            raise InvalidDatabaseConnectionEnvironmentVariablesException(
                f'Variáveis de ambiente ausentes para conexão ao PostgreSQL: {formatted_missing_vars}.')

    def __create_session(self) -> AsyncSession:
        try:
            return self.__session_factory()
        except Exception as e:
            raise FailedDatabaseSessionCreationException(
                message=f'Exceção ao criar sessão no banco de dados PostgreSQL.') from e

    async def create_database_tables(self) -> None:
        logger.info("PostgreSQLDBConnectionHandler: Criando tabelas do banco de dados.")
        try:
            async with self.__async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
        except Exception as e:
            raise FailedDatabaseTableCreationException(
                'Exceção ao criar tabelas no banco de dados PostgreSQL.') from e

        logger.info("PostgreSQLDBConnectionHandler: Tabelas do banco de dados criadas com sucesso.")

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.session:
            await self.session.close()
        await self.__async_engine.dispose()
