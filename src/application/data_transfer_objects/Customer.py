from uuid import UUID, uuid4
from pydantic import BaseModel, Field, field_validator

from src.application.data_transfer_objects.Company import Company


class Customer(BaseModel):
    id: UUID = Field(default_factory=uuid4,
                     description='Identificador único do cliente.')
    name: str = Field(...,
                      description='Nome do cliente que interage com o assistente.')
    email: str = Field(...,
                       description='E-mail do usuário autenticado.')
    company_position: str = Field(...,
                                  description='Cargo ou função do cliente na empresa.')
    company: Company = Field(...,
                             description='Empresa do cliente.')

    @field_validator('company', 'company_position', 'email', 'name', mode='before')
    @classmethod
    def reject_if_empty(cls, value: object) -> object:
        if (isinstance(value, str) and value.strip() == '') or value is None:
            raise ValueError(
                f"não pode ser vazio.")
        return value
