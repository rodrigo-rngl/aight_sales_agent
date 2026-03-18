from src.application.data_transfer_objects.CustomerRequest import CustomerRequest as CustomerRequestDTO
from src.application.data_transfer_objects.Customer import Customer as CustomerDTO
from src.application.data_transfer_objects.Company import Company as CompanyDTO
from src.domain.entities.CustomerRequest import CustomerRequest
from src.domain.entities.Customer import Customer
from src.domain.entities.Company import Company

from src.interface_adapters.mappers.customer_mapper import CustomerMapper


class CustomerRequestMapper:
    def __init__(self) -> None:
        self.customer_mapper = CustomerMapper()

    def dto_to_entity(self, dto: CustomerRequestDTO) -> CustomerRequest:
        customer_entity = self.customer_mapper.dto_to_entity(
            dto=dto.customer_profile)

        return CustomerRequest(
            customer_message=dto.customer_message,
            customer_profile=customer_entity,
            customer_intent=dto.customer_intent,
            current_stage_sales_funnel=dto.current_stage_sales_funnel,
            needs_retrieval=dto.needs_retrieval,
        )

    def entity_to_str_dict(self, entity: CustomerRequest) -> dict:
        customer_dict = self.customer_mapper.entity_to_str_dict(
            entity=entity.customer_profile)

        return {
            "customer_message": entity.customer_message,
            "customer_intent": entity.customer_intent,
            "current_stage_sales_funnel": entity.current_stage_sales_funnel,
            "needs_retrieval": entity.needs_retrieval,
            "customer_id": customer_dict.get("id", ""),
            "customer_email": customer_dict.get("email", ""),
            "customer_name": customer_dict.get("name", ""),
            "customer_company_position": customer_dict.get("company_position", ""),
            "customer_company_name": customer_dict.get("company_name", ""),
            "customer_company_segment": customer_dict.get("company_segment", ""),
            "customer_company_number_employees": customer_dict.get("company_number_employees", ""),
            "customer_company_monthly_revenue_range": customer_dict.get("company_monthly_revenue_range", ""),
            "customer_company_about_description": customer_dict.get("company_about_description", ""),
        }

    def entity_to_dto(self, entity: CustomerRequest) -> CustomerRequestDTO:
        customer_dto = self.customer_mapper.entity_to_dto(
            entity=entity.customer_profile)

        return CustomerRequestDTO(
            customer_message=entity.customer_message,
            customer_profile=customer_dto,
            customer_intent=entity.customer_intent,
            current_stage_sales_funnel=entity.current_stage_sales_funnel,
            needs_retrieval=entity.needs_retrieval,
            created_at=entity.created_at,
        )
