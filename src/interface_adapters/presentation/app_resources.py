import asyncio
import streamlit as st

from src.application.use_cases.AssistantResponseGenerator import AssistantResponseGenerator
from src.infrastructure.db.context_manager.postgresql_db_connection_handler import (
    PostgreSQLDBConnectionHandler,
)
from src.interface_adapters.composers.compose_assistant_response_generator_application import (
    compose_assistant_response_generator_application,
)
from src.config.logger_config import setup_logger

logger = setup_logger(name="app_resources")


@st.cache_resource(show_spinner="Criando schema do banco de dados...", )
def initialize_database_schema() -> None:
    try:
        asyncio.run(PostgreSQLDBConnectionHandler().create_database_tables())
    except Exception as exception:
        logger.error(
            "Falha ao criar o schema do banco de dados.",
            exc_info=exception,
        )
        raise


@st.cache_resource(show_spinner="Carregando os serviço do agente de vendas...")
def get_assistant_response_generator() -> AssistantResponseGenerator:
    try:
        return asyncio.run(compose_assistant_response_generator_application())
    except Exception as exception:
        logger.error(
            "Falha ao carregar o serviço do agente de vendas.",
            exc_info=exception,
        )
        raise
