import json
from typing import Dict, List

from src.application.use_cases.AssistantResponseGenerator import AssistantResponseGenerator
from src.application.use_cases.ContextRetrieverForAssistantResponse import ContextRetrieverForAssistantResponse

from src.infrastructure.information_retriever.fastembed_dense_embedder import FastembedDenseEmbedder
from src.infrastructure.information_retriever.qdrant_collection_ingestor import QdrantCollectionIngestor
from src.infrastructure.information_retriever.qdrant_vector_db_repository import QdrantVectorDBRepository
from src.infrastructure.information_retriever.qdrant_information_retriever_factory import QdrantInformationRetrieverFactory


async def compose_assistant_response_generator_application() -> AssistantResponseGenerator:
    embedder = FastembedDenseEmbedder()

    qdrant_repositories = await __assemble_qdrant_information_base_repositories(embedder)

    information_base_factory = QdrantInformationRetrieverFactory(
        information_retrivers=qdrant_repositories)

    context_retriever_for_assistant_response = ContextRetrieverForAssistantResponse(
        embedder=embedder,
        information_base_factory=information_base_factory)

    use_case_orquestrator = AssistantResponseGenerator(
        context_retriever_for_assistant_response)

    return use_case_orquestrator


async def __assemble_qdrant_information_base_repositories(embedder: FastembedDenseEmbedder) -> Dict[str, QdrantVectorDBRepository]:
    information_base_file_names = {'Aight': 'aight_information_base.json',
                                   'Diagnóstico de Maturidade Digital': 'maturity_diagnosis_information_base.json'}

    qdrant_repositories: Dict[str, QdrantVectorDBRepository] = {}

    for key, value in information_base_file_names.items():
        collection_name = key.lower().replace(" ", "_") + "_collection"
        qdrant_vector_db_repository = QdrantVectorDBRepository(
            collection_name=collection_name)

        await qdrant_vector_db_repository.create_collection(recreate_if_already_populated=False)

        if not await qdrant_vector_db_repository.collection_already_populated():
            with open(f"src/data/information_bases/{value}", "r", encoding="utf-8") as f:
                information_base: List[str] = json.load(f)

            collection_ingestor = QdrantCollectionIngestor(
                embbeder=embedder,
                repository=qdrant_vector_db_repository)
            await collection_ingestor.ingest(
                texts=information_base, batch_size=3)

        qdrant_repositories[key] = qdrant_vector_db_repository

    return qdrant_repositories
