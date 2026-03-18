from typing import Dict

from src.domain.entities.Company import Company as CompanyEntity
from src.domain.entities.Customer import Customer as CustomerEntity

from src.application.data_transfer_objects.Company import Company as CompanyDTO
from src.application.data_transfer_objects.Customer import Customer as CustomerDTO

from src.infrastructure.db.models import Customer as CustomerModel, Company as CompanyModel


class CustomerMapper:
    def model_to_entity(self, model: CustomerModel) -> CustomerEntity:
        company_entity = self.__company_model_to_entity(model.company)
        return CustomerEntity(
            id=model.id,
            email=model.email,
            name=model.name,
            company_position=model.company_position,
            company=company_entity,
        )

    def dto_to_entity(self, dto: CustomerDTO) -> CustomerEntity:
        company = self.__company_dto_to_entity(dto.company)
        return CustomerEntity(
            id=dto.id,
            email=dto.email,
            name=dto.name,
            company_position=dto.company_position,
            company=company,
        )

    def dto_to_str_dict(self, dto: CustomerDTO) -> Dict[str, str]:
        company_dict = self.__company_dto_to_str_dict(dto.company)
        return {
            "id": str(dto.id),
            "email": str(dto.email),
            "name": str(dto.name),
            "company_position": str(dto.company_position),
            "company_name": company_dict.get("name", ""),
            "company_segment": company_dict.get("segment", ""),
            "company_number_employees": company_dict.get("number_employees", ""),
            "company_monthly_revenue_range": company_dict.get("monthly_revenue_range", ""),
            "company_about_description": company_dict.get("about_description", ""),
        }

    def entity_to_str_dict(self, entity: CustomerEntity) -> Dict[str, str]:
        company_dict = self.__company_entity_to_str_dict(entity.company)
        return {
            "id": str(entity.id),
            "email": str(entity.email),
            "name": str(entity.name),
            "company_position": str(entity.company_position),
            "company_name": company_dict.get("name", ""),
            "company_segment": company_dict.get("segment", ""),
            "company_number_employees": company_dict.get("number_employees", ""),
            "company_monthly_revenue_range": company_dict.get("monthly_revenue_range", ""),
            "company_about_description": company_dict.get("about_description", ""),
        }

    def entity_to_dto(self, entity: CustomerEntity) -> CustomerDTO:
        company = self.__company_entity_to_dto(entity.company)
        return CustomerDTO(
            id=entity.id,
            email=entity.email,
            name=entity.name,
            company_position=entity.company_position,
            company=company,
        )

    @classmethod
    def __company_dto_to_entity(cls, dto: CompanyDTO) -> CompanyEntity:
        return CompanyEntity(
            name=dto.company_name,
            segment=dto.company_segment,
            number_employees=dto.number_employees,
            monthly_revenue_range=dto.monthly_revenue_range,
            about_description=dto.about_description,
        )

    @classmethod
    def __company_dto_to_str_dict(cls, dto: CompanyDTO) -> Dict[str, str]:
        return {
            "name": str(dto.company_name),
            "segment": str(dto.company_segment),
            "number_employees": str(dto.number_employees),
            "monthly_revenue_range": str(dto.monthly_revenue_range),
            "about_description": str(dto.about_description),
        }

    @classmethod
    def __company_entity_to_str_dict(cls, entity: CompanyEntity) -> Dict[str, str]:
        return {
            "name": str(entity.name),
            "segment": str(entity.segment),
            "number_employees": str(entity.number_employees),
            "monthly_revenue_range": str(entity.monthly_revenue_range),
            "about_description": str(entity.about_description),
        }

    @classmethod
    def __company_entity_to_dto(cls, entity: CompanyEntity) -> CompanyDTO:
        return CompanyDTO(
            company_name=entity.name,
            company_segment=entity.segment,
            number_employees=entity.number_employees,
            monthly_revenue_range=entity.monthly_revenue_range,
            about_description=entity.about_description,
        )

    @classmethod
    def __company_model_to_entity(cls, model: CompanyModel) -> CompanyEntity:
        return CompanyEntity(
            name=model.name,
            segment=model.segment.value,
            number_employees=model.number_employees,
            monthly_revenue_range=model.monthly_revenue_range.value,
            about_description=model.about_description,
        )
