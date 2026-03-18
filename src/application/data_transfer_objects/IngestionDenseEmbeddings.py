from typing import List
from pydantic import BaseModel, Field


class IngestionDenseEmbeddings(BaseModel):
    dense: List[List[float]] = Field(
        ..., description="Lista de embeddings densos, onde cada embedding é uma lista de floats.")
