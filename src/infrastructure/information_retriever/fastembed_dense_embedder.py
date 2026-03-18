import asyncio
from typing import List, Any
from fastembed import TextEmbedding

from src.application.data_transfer_objects.QueryDenseEmbedding import QueryDenseEmbedding
from src.application.data_transfer_objects.IngestionDenseEmbeddings import IngestionDenseEmbeddings

from src.exceptions.FailedFastembedDenseEmbeddingCreationException import FailedFastembedDenseEmbeddingCreationException

from src.config.logger_config import setup_logger
logger = setup_logger(name="FastembedDenseEmbedder")


class FastembedDenseEmbedder:
    def __init__(self) -> None:
        self.embedding_model = self.__initialize_embedding_model()

    async def embed_ingestion(self, texts: List[str]) -> IngestionDenseEmbeddings:
        logger.info(f"FastembedDenseEmbedder: Transformando {len(texts)} parágrafos em embeddings.")

        dense_vecs = await asyncio.to_thread(self.__generate_dense_embedding, texts)

        logger.info("FastembedDenseEmbedder: Embeddings criados com sucesso.")
        return IngestionDenseEmbeddings(
            dense=dense_vecs
        )

    async def embed_query(self, query: str) -> QueryDenseEmbedding:
        logger.info(
            "FastembedDenseEmbedder: Transformando query em embeddings.")

        dense_vec = await asyncio.to_thread(self.__generate_dense_embedding, query)

        logger.info("FastembedDenseEmbedder: Embeddings criados com sucesso.")
        return QueryDenseEmbedding(
            dense=dense_vec)

    @classmethod
    def __initialize_embedding_model(cls) -> TextEmbedding:
        logger.info(
            "FastembedDenseEmbedder: Inicializando modelo de embeddings para busca semântica.")

        dense_embedding_model = TextEmbedding(
            'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

        logger.info("FastembedDenseEmbedder: O Dense Embedding foi inicializado com sucesso.")

        return dense_embedding_model

    def __generate_dense_embedding(self, texts: str | List[str]) -> List[Any]:
        try:
            dense_embedding = self.embedding_model.embed(texts)

        except Exception as e:
            exception_message = 'Exceção ao gerar Dense Embedding'

            if isinstance(texts, list):
                exception_message = 'Exceção ao gerar Dense Embeddings'

            raise FailedFastembedDenseEmbeddingCreationException(
                exception_message) from e

        if isinstance(texts, str):
            return next(iter(dense_embedding)).tolist()

        if isinstance(texts, list):
            return [vector.tolist() for vector in dense_embedding]

        raise TypeError(
            "O tipo de 'texts' não é válido.")
