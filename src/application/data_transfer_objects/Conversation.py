from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Optional, List, Dict, Literal

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(ZoneInfo("America/Sao_Paulo"))


class Conversation(BaseModel):
    id: Optional[str] = Field(
        default=None, description='Identificador único da conversa.')
    messages: List[Dict[str, str]] = Field(
        default=[], description='Lista das mensagens trocadas entre usuário e assistente.')
    status: Literal['OPEN', 'CLOSED'] = Field(
        default='OPEN', description='Status atual da conversa.')
    current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION',
                                        'SUBMISSION_OF_PROPOSAL',
                                        'CUSTOMER_WON', 'CUSTOMER_LOST'] = Field(
        default='NEW_CUSTOMER', description='Estágio atual do cliente no funil de vendas.')
    created_at: datetime = Field(
        default_factory=utc_now,
        description='Data/hora de criação da conversa.')
    updated_at: datetime = Field(
        default_factory=utc_now,
        description='Data/hora da última atualização da conversa.')
