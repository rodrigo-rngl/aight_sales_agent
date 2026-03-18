from typing import List
from qdrant_client.http.models import QueryResponse
from src.application.data_transfer_objects.SearchOutput import SearchOutput
from src.application.data_transfer_objects.QueryDenseEmbedding import QueryDenseEmbedding
from src.infrastructure.information_retriever.context_manager.qdrant_vector_db_connection_handler import QdrantVectorDBConnectionHandler

from src.exceptions.FailedQdrantDensePointsSearchException import FailedQdrantDensePointsSearchException
from src.exceptions.FailedQdrantSearchOutputCreationException import FailedQdrantSearchOutputCreationException

from src.config.logger_config import setup_logger
logger = setup_logger(name="QdrantDensePointsSearcher")


class QdrantDensePointsSearcher():
    async def search(self, collection_name: str, embedding: QueryDenseEmbedding, top_k: int) -> List[SearchOutput]:
        try:
            logger.info(
                f"QdrantDensePointsSearcher: Realizando busca semântica na coleção {collection_name} com top_k={top_k}.")

            async with QdrantVectorDBConnectionHandler() as qdrant:
                search_result = await qdrant.client.query_points(
                    collection_name=collection_name,
                    query=embedding.dense,
                    using="dense",
                    limit=top_k
                )

        except Exception as e:
            raise FailedQdrantDensePointsSearchException(
                f"Exceção ao realizar busca semântica na coleção {collection_name}.") from e

        return self.__create_search_outputs(search_result)

    @classmethod
    def __create_search_outputs(cls, search_result: QueryResponse) -> List[SearchOutput]:
        try:
            search_outputs_list = [SearchOutput(
                text=point.payload['text'],
                similarity_score=point.score
            ) for point in search_result.points if point.payload != None]

        except Exception as e:
            raise FailedQdrantSearchOutputCreationException(
                "Exceção ao criar SearchOutput a partir do resultado da busca semântica.") from e

        return search_outputs_list
