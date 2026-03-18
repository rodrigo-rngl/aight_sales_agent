from pydantic import BaseModel, Field


class AssistantResponse(BaseModel):
    assistant_message: str = Field(...,
                                   description='Resposta do assistente de vendas para pergunta recebida do usuário.')
