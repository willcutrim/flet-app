from models.dto.customer_dto import CustomerDTO
from services.api_client import api_client, response_list, response_object


class CustomerService:
    endpoint = "/customers/"

    def list_customers(self, search: str = "") -> list[CustomerDTO]:
        params = {"nome": search}
        return [_customer_from_api(item) for item in response_list(api_client.get(self.endpoint, params=params))]

    def get_customer(self, customer_id) -> CustomerDTO | None:
        if not customer_id:
            return None

        return _customer_from_api(response_object(api_client.get(f"{self.endpoint}{customer_id}/")))

    def create_customer(self, customer_data: dict) -> CustomerDTO:
        return _customer_from_api(response_object(api_client.post(self.endpoint, data=_customer_to_api(customer_data))))

    def update_customer(self, customer_id, customer_data: dict) -> CustomerDTO:
        return _customer_from_api(response_object(api_client.patch(f"{self.endpoint}{customer_id}/", data=_customer_to_api(customer_data))))

    def inactivate_customer(self, customer_id) -> CustomerDTO:
        return _customer_from_api(response_object(api_client.post(f"{self.endpoint}{customer_id}/inactivate/")))

    def activate_customer(self, customer_id) -> CustomerDTO:
        return _customer_from_api(response_object(api_client.post(f"{self.endpoint}{customer_id}/activate/")))


def _customer_from_api(data: dict) -> CustomerDTO:
    return CustomerDTO(
        id=data.get("id"),
        name=data.get("name") or "",
        phone=data.get("phone") or "",
        email=data.get("email") or "",
        document=data.get("document") or "",
        birth_date=data.get("birth_date") or "",
        notes=data.get("notes") or "",
        active=bool(data.get("is_active", data.get("active", True))),
    )


def _customer_to_api(customer_data: dict) -> dict:
    return {
        "name": customer_data.get("name", ""),
        "phone": customer_data.get("phone", ""),
        "email": customer_data.get("email", ""),
        "document": customer_data.get("document", ""),
        "birth_date": _date_to_api(customer_data.get("birth_date", "")),
        "notes": customer_data.get("notes", ""),
    }


def _date_to_api(value: str) -> str | None:
    value = (value or "").strip()
    if not value:
        return None

    parts = value.split("/")
    if len(parts) == 3:
        return f"{parts[2]}-{parts[1]}-{parts[0]}"

    return value


customer_service = CustomerService()
