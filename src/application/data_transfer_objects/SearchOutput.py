from pydantic import BaseModel, Field


class SearchOutput(BaseModel):
    text: str = Field(...,
                      description="Texto associado ao ponto retornado na busca semântica.")
    similarity_score: float = Field(
        ..., description="Score de similaridade do ponto retornado na busca semântica.")
