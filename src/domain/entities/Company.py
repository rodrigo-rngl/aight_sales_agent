from typing import Literal


class Company:
    def __init__(self,
                 name: str,
                 segment: Literal["Comércio", "Educação", "Saúde e Bem-estar",
                                  "Tecnologia da Informação (TI)", "Marketing e Publicidade",
                                  "Serviços Jurídicos", "Serviços Contábeis", "Serviços Imobiliários",
                                  "Entreterimento e Cultura", "Audiovisual", "Outros"],
                 number_employees: int,
                 monthly_revenue_range: Literal["Não sei responder.", "Sem rendimento no momento.",
                                                "Até R$6 mil", "De R$6 mil a R$30 mil.", "Mais de R$30 mil."],
                 about_description: str) -> None:
        self.name: str = name
        self.segment: Literal["Comércio", "Educação", "Saúde e Bem-estar",
                              "Tecnologia da Informação (TI)", "Marketing e Publicidade",
                              "Serviços Jurídicos", "Serviços Contábeis", "Serviços Imobiliários",
                              "Entreterimento e Cultura", "Audiovisual", "Outros"] = segment
        self.number_employees: int = number_employees
        self.monthly_revenue_range: Literal["Não sei responder.", "Sem rendimento no momento.",
                                            "Até R$6 mil", "De R$6 mil a R$30 mil.", "Mais de R$30 mil."] = monthly_revenue_range
        self.about_description: str = about_description
