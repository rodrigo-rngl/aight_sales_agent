from typing import Literal, Optional
from datetime import datetime
from src.domain.entities.Customer import Customer


class CustomerRequest:
    def __init__(self,
                 customer_message: str,
                 customer_profile: Customer,
                 customer_intent: Literal['GET_TO_KNOW_THE_PRODUCT', 'GET_TO_KNOW_THE_COMPANY', 'ANWSER_QUALIFICATION_QUESTIONS',
                                          'EXPOSE_HIS_PAIN', 'GET_TO_KNOW_ABOUT_THE_PRODUCT_PRICE', 'SEE_EXAMPLE', 'GENERATE_PROPOSAL',
                                          'SCHEDULE_CALL', 'PURCHASE', 'REJECT', 'WAIT', 'FOLLOW_UP_LATER'],
                 current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION', 'SUBMISSION_OF_PROPOSAL',
                                                     'CUSTOMER_WON', 'CUSTOMER_LOST'],
                 needs_retrieval: Optional[Literal["Diagnóstico de Maturidade Digital", "Aight"]],
                 created_at: Optional[datetime] = None) -> None:
        self.customer_message = customer_message
        self.customer_profile = customer_profile
        self.customer_intent: Literal['GET_TO_KNOW_THE_PRODUCT', 'GET_TO_KNOW_THE_COMPANY', 'ANWSER_QUALIFICATION_QUESTIONS',
                                      'EXPOSE_HIS_PAIN', 'GET_TO_KNOW_ABOUT_THE_PRODUCT_PRICE', 'SEE_EXAMPLE', 'GENERATE_PROPOSAL',
                                      'SCHEDULE_CALL', 'PURCHASE', 'REJECT', 'WAIT', 'FOLLOW_UP_LATER'] = customer_intent
        self.current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION', 'SUBMISSION_OF_PROPOSAL',
                                                 'CUSTOMER_WON', 'CUSTOMER_LOST'] = current_stage_sales_funnel
        self.needs_retrieval: Optional[Literal["Diagnóstico de Maturidade Digital", "Aight"]] = needs_retrieval
        self.created_at = created_at or datetime.now()
