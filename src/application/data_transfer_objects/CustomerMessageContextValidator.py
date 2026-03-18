from typing import Optional, Literal
from pydantic import BaseModel, Field


class CustomerRequestContextValidator(BaseModel):
    customer_message: str = Field(...,
                                  description='Mensagem enviada pelo cliente.')
    customer_intent: Literal['GET_TO_KNOW_THE_PRODUCT', 'GET_TO_KNOW_THE_COMPANY', 'ANWSER_QUALIFICATION_QUESTIONS',
                             'EXPOSE_HIS_PAIN', 'GET_TO_KNOW_ABOUT_THE_PRODUCT_PRICE', 'SEE_EXAMPLE', 'GENERATE_PROPOSAL',
                             'SCHEDULE_CALL', 'PURCHASE', 'REJECT', 'WAIT', 'FOLLOW_UP_LATER'] = Field(...,
                                                                                                       description='Intenção identificada na mensagem do cliente.')
    current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION', 'SUBMISSION_OF_PROPOSAL',
                                        'CUSTOMER_WON', 'CUSTOMER_LOST'] = Field(...,
                                                                                 description='Estágio atual do cliente no funil de vendas.')
    needs_retrieval: Optional[Literal['Diagnóstico de Maturidade Digital', 'Aight']] = Field(
        default=None, description='Base de conhecimento que precisa ser consultada, se necessário.')


class CustomerMessageContextValidator(BaseModel):
    action: Literal['proceed', 'ask_clarifying', 'reject'] = Field(...,
                                                                   description='Decisão do modelo sobre como proceder com a mensagem do cliente.')
    reasons: str = Field(...,
                         description='Justificativas para a decisão, explicando a relação da mensagem com o contexto de vendas.')
    confidence: float = Field(...,
                              ge=0.0,
                              le=1.0,
                              description='Nível de confiança do modelo para a decisão tomada.')
    customer_request: Optional[CustomerRequestContextValidator] = Field(
        description='Dados da requisição enviada pelo cliente.')
