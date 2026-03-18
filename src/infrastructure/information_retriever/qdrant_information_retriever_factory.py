from typing import Dict, Literal

from src.exceptions.InformationRetrieverNotImplementedException import InformationRetrieverNotImplementedException

from src.infrastructure.information_retriever.qdrant_vector_db_repository import QdrantVectorDBRepository


class QdrantInformationRetrieverFactory:
    def __init__(self, information_retrivers: Dict[str, QdrantVectorDBRepository]) -> None:
        self.__INFORMATION_RETRIEVERS = information_retrivers

    def create(self, needs_retrieval: Literal['Diagnóstico de Maturidade Digital', 'Aight']) -> QdrantVectorDBRepository:
        retrievers_cls = self.__INFORMATION_RETRIEVERS.get(
            needs_retrieval)

        if not retrievers_cls:
            raise InformationRetrieverNotImplementedException(
                f'O tipo de recuperador de informações "{needs_retrieval}" não foi implementado.')

        return retrievers_cls
