import asyncio

from typing import List

from src.infrastructure.information_retriever.fastembed_dense_embedder import FastembedDenseEmbedder
from src.infrastructure.information_retriever.qdrant_vector_db_repository import QdrantVectorDBRepository
from src.infrastructure.information_retriever.dense_ingestion_point_structures_creator import DenseIngestionPointStructuresCreator

from src.config.logger_config import setup_logger
logger = setup_logger(name="QdrantVectorDBRepository")


class QdrantCollectionIngestor:
    def __init__(self,
                 embbeder: FastembedDenseEmbedder,
                 repository: QdrantVectorDBRepository) -> None:
        self.embedder = embbeder
        self.repository = repository
        self.__batch_semaphore = asyncio.Semaphore(2)
        self.__batch_position = 0

    async def ingest(self, texts: List[str], batch_size: int = 3) -> None:
        n_batches = (len(texts) + batch_size - 1) // batch_size
        logger.info(
            f"QdrantCollectionIngestor: Iniciando a ingestão de {len(texts)} textos em {n_batches} batches.")

        tasks = [
            self.__process_batch(texts[i: i + batch_size])
            for i in range(0, len(texts), batch_size)
        ]

        await asyncio.gather(*tasks, return_exceptions=False)

    async def __process_batch(self, texts: List[str]) -> None:
        async with self.__batch_semaphore:
            self.__batch_position += 1
            batch_position = self.__batch_position

            logger.info(
                f"QdrantCollectionIngestor: Enviando {len(texts)} parágrafos no {batch_position}º batch.")

            embeddings = await self.embedder.embed_ingestion(
                texts=texts)

            ingestion_point_structures_creator = DenseIngestionPointStructuresCreator(
                embeddings=embeddings)

            ingestion_points = ingestion_point_structures_creator.create(
                texts=texts)

            await self.repository.upsert_points(ingestion_points=ingestion_points)

            logger.info(
                f"QdrantCollectionIngestor: {len(texts)} parágrafos do {batch_position}º batch foram transformados com sucesso.")
