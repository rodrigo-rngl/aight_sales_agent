from typing import List
from pydantic import BaseModel, Field


class QueryDenseEmbedding(BaseModel):
    dense: List[float] = Field(
        ..., description="Vetor de embedding denso a ser utilizado na busca semântica.")
