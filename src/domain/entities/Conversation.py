from datetime import datetime
from typing import Literal, Optional


class Conversation:
    def __init__(self,
                 id: str,
                 status: Literal["OPEN", "CLOSED"] = "OPEN",
                 current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION',
                                                     'SUBMISSION_OF_PROPOSAL',
                                                     'CUSTOMER_WON', 'CUSTOMER_LOST'] = 'NEW_CUSTOMER',
                 created_at: Optional[datetime] = None,
                 updated_at: Optional[datetime] = None) -> None:

        self.id = id
        self.status: Literal["OPEN", "CLOSED"] = status
        self.current_stage_sales_funnel: Literal['NEW_CUSTOMER', 'CUSTOMER_QUALIFICATION',
                                                 'SUBMISSION_OF_PROPOSAL',
                                                 'CUSTOMER_WON', 'CUSTOMER_LOST'] = current_stage_sales_funnel
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or self.created_at
