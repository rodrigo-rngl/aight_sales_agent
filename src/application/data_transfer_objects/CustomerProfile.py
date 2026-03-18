from typing import Literal
from pydantic import BaseModel, Field, field_validator


class CustomerProfile(BaseModel):
    name: str = Field(...,
                      description='Nome do cliente que interage com o assistente.')
    email: str = Field(...,
                       description='E-mail do usuário autenticado.')
    company_position: str = Field(...,
                                  description='Cargo ou função do cliente na empresa.')
    company_name: str = Field(...,
                              description='Nome da empresa do cliente.')
    company_segment: Literal['Comércio', 'Educação', 'Saúde e Bem-estar',
                             'Tecnologia da Informação (TI)', 'Marketing e Publicidade',
                             'Serviços Jurídicos', 'Serviços Contábeis', 'Serviços Imobiliários',
                             'Entreterimento e Cultura', 'Audiovisual', 'Outros'] = Field(
        description='Segmento de atuação da empresa.')
    number_employees: int = Field(...,
                                  description='Número de colaboradores da empresa.')
    monthly_revenue_range: Literal['Não sei responder.', 'Sem rendimento no momento.',
                                   'Até R$6 mil', 'De R$6 mil a R$30 mil.', 'Mais de R$30 mil.'] = Field(...,
                                                                                                         description='Faixa de faturamento mensal da empresa.')
    about_description: str = Field(...,
                                   description='Descrição livre sobre a empresa.')

    @field_validator(
        'about_description',
        'monthly_revenue_range',
        'number_employees',
        'company_segment',
        'company_name',
        'company_position',
        'email',
        'name',
        mode='before'
    )
    @classmethod
    def reject_if_empty(cls, value: object) -> object:
        if (isinstance(value, str) and value.strip() == '') or value is None:
            raise ValueError(
                f"não pode ser vazio.")
        return value

    @field_validator('number_employees', mode='before')
    @classmethod
    def reject_if_negative(cls, value: object) -> object:
        if (isinstance(value, int) and value < 0):
            raise ValueError(
                f"não pode ser negativo.")
        return value
