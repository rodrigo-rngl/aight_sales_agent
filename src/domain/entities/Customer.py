from uuid import UUID
from src.domain.entities.Company import Company


class Customer:
    def __init__(self,
                 id: UUID,
                 name: str,
                 email: str,
                 company_position: str,
                 company: Company) -> None:
        self.id = id
        self.name = name
        self.email = email
        self.company_position = company_position
        self.company = company
