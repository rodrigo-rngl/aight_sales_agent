from typing import Literal

from pydantic import BaseModel, Field


class ConversationUpdaterInput(BaseModel):
    conversation_id: str = Field(...,
                                 description='Identificador único do histórico da conversa contém a mensagem.')
    conversation_status: Literal['OPEN', 'CLOSED'] = Field(...,
                                                           description='Status que a mensagem deseja definir ao histórico da conversa.')
    current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION', 'SUBMISSION_OF_PROPOSAL',
                                        'CUSTOMER_WON', 'CUSTOMER_LOST'] = Field(...,
                                                                                 description='Estágio atual do funil de vendas que a conversa está.')
