from qdrant_client.http.models import VectorParams, Distance
from src.infrastructure.information_retriever.context_manager.qdrant_vector_db_connection_handler import QdrantVectorDBConnectionHandler

from src.config.logger_config import setup_logger
logger = setup_logger(name="QdrantDenseCollectionCreator")


class QdrantDenseCollectionCreator():
    async def create(self, collection_name: str) -> None:
        async with QdrantVectorDBConnectionHandler() as qdrant:
            try:
                logger.info(f"QdrantDenseCollectionCreator: Criando a coleção '{collection_name}'.")
                await qdrant.client.create_collection(
                    collection_name=collection_name,
                    vectors_config={
                        "dense": VectorParams(size=384, distance=Distance.COSINE)}
                )

                logger.info(
                    f"QdrantDenseCollectionCreator: A coleção '{collection_name}' foi criada com sucesso.")

            except Exception as exception:
                logger.exception(f"QdrantDenseCollectionCreator: Exceção ao criar a coleção no Qdrant. "
                                 f"Exception: {exception}.")
                raise
