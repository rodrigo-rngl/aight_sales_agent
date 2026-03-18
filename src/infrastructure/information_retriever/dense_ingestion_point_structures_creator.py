from uuid import uuid4
from typing import List
from qdrant_client.http.models import PointStruct
from src.application.data_transfer_objects.IngestionDenseEmbeddings import IngestionDenseEmbeddings

from src.exceptions.FailedDenseIngestionPointSctructuresCreationException import FailedDenseIngestionPointSctructuresCreationException

from src.config.logger_config import setup_logger
logger = setup_logger(name="DenseIngestionPointStructuresCreators")


class DenseIngestionPointStructuresCreator:
    def __init__(self, embeddings: IngestionDenseEmbeddings) -> None:
        self.embeddings = embeddings

    def create(self, texts: List[str]) -> List[PointStruct]:
        logger.info(
            f"DenseIngestionPointStructuresCreator: Transformando {len(texts)} textos e embeddings em estruturas de pontos para ingestão.")

        ingestion_points_list = []

        for embedding, text in zip(self.embeddings.dense, texts):
            try:
                point = PointStruct(
                    id=uuid4(),
                    vector={
                        "dense": embedding
                    },
                    payload={"text": text}
                )

                ingestion_points_list.append(point)

            except Exception as e:
                raise FailedDenseIngestionPointSctructuresCreationException(
                    'Exceção ao criar um estrutura de ponto de ingestão.') from e

        logger.info(
            f"DenseIngestionPointStructuresCreator: {len(ingestion_points_list)} estruturas de pontos de ingestão criadas com sucesso.")

        return ingestion_points_list
