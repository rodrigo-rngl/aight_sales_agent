from typing import List
from qdrant_client.http.models import PointStruct
from datetime import datetime, timezone, timedelta
from src.application.data_transfer_objects.SearchOutput import SearchOutput
from src.application.data_transfer_objects.QueryDenseEmbedding import QueryDenseEmbedding
from src.infrastructure.information_retriever.context_manager.qdrant_vector_db_connection_handler import QdrantVectorDBConnectionHandler
from src.infrastructure.information_retriever.qdrant_dense_points_searcher import QdrantDensePointsSearcher
from src.infrastructure.information_retriever.qdrant_dense_collection_creator import QdrantDenseCollectionCreator
from src.exceptions.QdrantVectorDBException import QdrantVectorDBException
from src.exceptions.QdrantCollectionNotExistsExeception import QdrantCollectionNotExistsExeception
from src.exceptions.QdrantCollectionNotAlreadyPopulatedExeception import QdrantCollectionNotAlreadyPopulatedExeception

from src.config.logger_config import setup_logger
logger = setup_logger(name="QdrantVectorDBRepository")


class QdrantVectorDBRepository:
    def __init__(self, collection_name: str) -> None:
        self.collection_name = collection_name
        self.collection_creator = QdrantDenseCollectionCreator()
        self.points_searcher = QdrantDensePointsSearcher()

    async def create_collection(self, recreate_if_already_populated: bool = False) -> None:
        if not await self.__collection_already_exist():
            logger.info(
                f"QdrantVectorDBRepository: A coleção '{self.collection_name}' será criada.")
            await self.collection_creator.create(
                collection_name=self.collection_name)
            return None

        if await self.collection_already_populated():
            logger.info(
                f"QdrantVectorDBRepository: A coleção '{self.collection_name}' já existe e já possui dados.")

            if recreate_if_already_populated:
                logger.info(
                    f"QdrantVectorDBRepository: A coleção '{self.collection_name}' será recriada.")
                await self.__delete_collection()
                await self.collection_creator.create(
                    collection_name=self.collection_name)

            return None

        logger.info(
            f"QdrantVectorDBRepository: A coleção '{self.collection_name}' já existe.")

    async def upsert_points(self, ingestion_points: List[PointStruct]) -> None:
        try:
            async with QdrantVectorDBConnectionHandler() as qdrant:
                logger.info(
                    f"QdrantVectorDBRepository: Enviando {len(ingestion_points)} estruturas de pontos de ingestão para '{self.collection_name}'.")

                if not await self.__collection_already_exist():
                    raise QdrantCollectionNotExistsExeception(
                        f"A coleção '{self.collection_name}' não existe!")

                await qdrant.client.upsert(
                    collection_name=self.collection_name, points=ingestion_points)

                logger.info(
                    "QdrantVectorDBRepository: As estruturas de pontos de ingestão foram enviadas com sucesso.")

                await self.__get_collection_points_count()

        except Exception as e:
            raise QdrantVectorDBException(
                f"Exceção ao inserir as estruturas de pontos de ingestão na coleção '{self.collection_name}'.") from e

    async def search_points(self, embedding: QueryDenseEmbedding, top_k: int) -> List[SearchOutput]:
        logger.info("QdrantVectorDBRepository: Iniciando a busca de pontos vetoriais.")

        UTC_MINUS_3 = timezone(timedelta(hours=-3))
        start_time = datetime.now(tz=UTC_MINUS_3)

        if not await self.collection_already_populated():
            raise QdrantCollectionNotAlreadyPopulatedExeception(
                f"A coleção '{self.collection_name}' não existe! Assim, não há como realizar a busca de pontos vetoriais.")

        search_outputs: List[SearchOutput] = await self.points_searcher.search(
            collection_name=self.collection_name,
            embedding=embedding,
            top_k=top_k)

        search_time_ms = self.__calculate_search_time(start_time=start_time)

        logger.info(
            f"QdrantVectorDBRepository: Pontos vetoriais retornados com sucesso. Tempo de busca: {search_time_ms}ms.")

        return search_outputs

    async def __get_collection_points_count(self) -> None:
        try:
            async with QdrantVectorDBConnectionHandler() as qdrant:
                collection_info = await qdrant.client.get_collection(self.collection_name)
                logger.info(
                    f"QdrantVectorDBRepository: A coleção '{self.collection_name}' agora possui {collection_info.points_count} pontos de ingestão.")

        except Exception as e:
            raise QdrantVectorDBException(
                f"Exceção ao obter informações sobre a coleção '{self.collection_name}'.") from e

    async def collection_already_populated(self) -> bool:
        if not await self.__collection_already_exist():
            raise QdrantCollectionNotExistsExeception(
                f"A coleção '{self.collection_name}' não existe! Com isso, não dá para checar se a mesma está populada.")

        try:
            async with QdrantVectorDBConnectionHandler() as qdrant:
                count_result = await qdrant.client.count(collection_name=self.collection_name)
                return int(count_result.count) > 0

        except Exception as e:
            raise QdrantVectorDBException(
                f"Ocorreu uma falha ao verificar se a coleção '{self.collection_name}' no Qdrant já está populada.") from e

    async def __collection_already_exist(self) -> bool:
        try:
            async with QdrantVectorDBConnectionHandler() as qdrant:
                return await qdrant.client.collection_exists(collection_name=self.collection_name)

        except Exception as e:
            raise QdrantVectorDBException(
                f"Ocorreu uma falha ao verificar se a coleção '{self.collection_name}' no Qdrant existe.") from e

    async def __delete_collection(self) -> None:
        try:
            async with QdrantVectorDBConnectionHandler() as qdrant:
                await qdrant.client.delete_collection(
                    collection_name=self.collection_name)
                logger.info(
                    f"QdrantVectorDBRepository: A coleção '{self.collection_name}' foi excluída com sucesso.")

        except Exception as e:
            raise QdrantVectorDBException(
                f"Ocorreu uma falha ao excluir a coleção '{self.collection_name}' do Qdrant.") from e

    @classmethod
    def __calculate_search_time(cls, start_time: datetime) -> int:
        end_time = datetime.now(tz=start_time.tzinfo)
        return int((end_time - start_time).total_seconds() * 1000)
