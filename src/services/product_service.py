from models.dto.product_dto import ProductDTO
from services.api_client import api_client, response_list, response_object


class ProductService:
    endpoint = "/products/"

    def list_products(self, search: str = "") -> list[ProductDTO]:
        params = {"nome": search}
        return [_product_from_api(item) for item in response_list(api_client.get(self.endpoint, params=params))]

    def get_product(self, product_id) -> ProductDTO | None:
        if not product_id:
            return None

        return _product_from_api(response_object(api_client.get(f"{self.endpoint}{product_id}/")))

    def create_product(self, product_data: dict) -> ProductDTO:
        payload = _product_to_api(product_data)
        return _product_from_api(response_object(api_client.post(self.endpoint, data=payload)))

    def update_product(self, product_id, product_data: dict) -> ProductDTO:
        payload = _product_to_api(product_data)
        return _product_from_api(response_object(api_client.patch(f"{self.endpoint}{product_id}/", data=payload)))

    def inactivate_product(self, product_id) -> ProductDTO:
        return _product_from_api(response_object(api_client.post(f"{self.endpoint}{product_id}/inactivate/")))


def _product_from_api(data: dict) -> ProductDTO:
    return ProductDTO(
        id=data.get("id"),
        name=data.get("name") or "",
        description=data.get("short_description") or data.get("description") or "",
        sku=data.get("sku") or "",
        category=data.get("category") or "",
        sale_price=float(data.get("sale_price") or 0),
        cost_price=float(data.get("cost_price") or 0),
        stock=int(float(data.get("stock") or 0)),
        unit=data.get("unit") or "un",
        active=bool(data.get("is_active", data.get("active", True))),
    )


def _product_to_api(product_data: dict) -> dict:
    return {
        "name": product_data.get("name", ""),
        "short_description": product_data.get("description", ""),
        "sku": product_data.get("sku", ""),
        "category": product_data.get("category", ""),
        "sale_price": product_data.get("sale_price", 0),
        "cost_price": product_data.get("cost_price", 0),
        "stock": product_data.get("stock", 0),
        "unit": product_data.get("unit", "un"),
    }


product_service = ProductService()
