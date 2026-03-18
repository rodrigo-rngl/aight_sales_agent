from typing import Literal

from src.exceptions.InformationRetrieverNotImplementedException import InformationRetrieverNotImplementedException

from src.infrastructure.information_retriever.qdrant_information_retriever_factory import QdrantInformationRetrieverFactory
from src.infrastructure.information_retriever.fastembed_dense_embedder import FastembedDenseEmbedder

from src.config.logger_config import setup_logger
logger = setup_logger(name="ContextRetrieverForAssistantResponse")


class ContextRetrieverForAssistantResponse:
    def __init__(self,
                 embedder: FastembedDenseEmbedder,
                 information_base_factory: QdrantInformationRetrieverFactory) -> None:
        self.information_base_factory = information_base_factory
        self.embedder = embedder

    async def retrieve(self, needs_retrieval: Literal['Diagnóstico de Maturidade Digital', 'Aight'], customer_message: str) -> str | None:
        logger.info(
            "ContextRetrieverForAssistantResponse: Iniciando recuperação de contexto para resposta do assistente.")
        try:
            information_base_repository = self.information_base_factory.create(
                needs_retrieval)

            query_embedding = await self.embedder.embed_query(query=customer_message)

            outputs = await information_base_repository.search_points(embedding=query_embedding,
                                                                      top_k=2)

        except InformationRetrieverNotImplementedException:
            logger.warning(
                "ContextRetrieverForAssistantResponse: Recuperador não implementado para a base informada."
            )
            return None

        context = ""
        for output in outputs:
            context += f"{output.text}\n\n"

        logger.info(
            f"ContextRetrieverForAssistantResponse: Contexto recuperado com {len(outputs)} trechos."
        )
        return context.strip()
