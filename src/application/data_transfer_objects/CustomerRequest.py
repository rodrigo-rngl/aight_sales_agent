from typing import Literal, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from src.application.data_transfer_objects.Customer import Customer


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class CustomerRequest(BaseModel):
    customer_message: str = Field(...,
                                  description='Mensagem enviada pelo cliente.')
    customer_profile: Customer = Field(...,
                                       description='Dados do cliente que originou a solicitação.')
    customer_intent: Literal['GET_TO_KNOW_THE_PRODUCT', 'GET_TO_KNOW_THE_COMPANY', 'ANWSER_QUALIFICATION_QUESTIONS',
                             'EXPOSE_HIS_PAIN', 'GET_TO_KNOW_ABOUT_THE_PRODUCT_PRICE', 'SEE_EXAMPLE', 'GENERATE_PROPOSAL',
                             'SCHEDULE_CALL', 'PURCHASE', 'REJECT', 'WAIT', 'FOLLOW_UP_LATER'] = Field(...,
                                                                                                       description='Intenção identificada na mensagem do cliente.')
    current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION', 'SUBMISSION_OF_PROPOSAL',
                                        'CUSTOMER_WON', 'CUSTOMER_LOST'] = Field(...,
                                                                                 description='Estágio atual do cliente no funil de vendas.')
    needs_retrieval: Optional[Literal['Diagnóstico de Maturidade Digital', 'Aight']] = Field(
        default=None, description='Base de conhecimento que precisa ser consultada, se necessário.')
    created_at: datetime = Field(default_factory=utc_now,
                                 description='Data/hora de recebimento da mensagem.')
