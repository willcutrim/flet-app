from datetime import datetime

from models.dto.sale_dto import SaleDTO
from services.api_client import api_client, response_list, response_object


class SaleService:
    endpoint = "/sales/"

    def list_sales(self, status: str = "", operator_id: str = "") -> list[SaleDTO]:
        params = {"status": status, "operador": operator_id}
        return [_sale_from_api(item) for item in response_list(api_client.get(self.endpoint, params=params))]

    def get_sale(self, sale_id) -> SaleDTO | None:
        if not sale_id:
            return None

        return _sale_from_api(response_object(api_client.get(f"{self.endpoint}{sale_id}/")))

    def create_sale(
        self,
        cash_register_id,
        items: list[dict],
        payment_method: str,
        customer_id=None,
        operator_id=None,
    ) -> SaleDTO:
        payload = {
            "cash_register_id": str(cash_register_id),
            "customer_id": str(customer_id) if customer_id else None,
            "payment_method": _payment_method_to_api(payment_method),
            "items": [
                {
                    "product_id": str(item["id"]),
                    "quantity": item["quantity"],
                }
                for item in items
            ],
        }
        if operator_id:
            payload["operator_id"] = str(operator_id)

        return _sale_from_api(response_object(api_client.post(self.endpoint, data=payload)))

    def cancel_sale(self, sale_id, reason: str, authorized_by_id=None) -> SaleDTO:
        payload = {"cancellation_reason": reason}
        if authorized_by_id:
            payload["authorized_by_id"] = str(authorized_by_id)

        return _sale_from_api(response_object(api_client.post(f"{self.endpoint}{sale_id}/cancel/", data=payload)))


def _sale_from_api(data: dict) -> SaleDTO:
    items = [_sale_item_from_api(item) for item in data.get("items", [])]
    items_count = sum(item["quantity"] for item in items)

    return SaleDTO(
        id=data.get("id"),
        code=data.get("code") or f"VEN-{str(data.get('id', ''))[:8]}",
        customer=data.get("customer_name") or "Cliente nao informado",
        operator=data.get("operator_name") or "",
        date=_format_datetime(data.get("performed_at") or data.get("created_at")),
        items_count=items_count or int(data.get("items_count") or 0),
        total=float(data.get("total") or 0),
        payment_method=data.get("payment_method_display") or _payment_method_label(data.get("payment_method")),
        status=data.get("status") or "pendente",
        cash_register_code=data.get("cash_register_id"),
        canceled_by=data.get("canceled_by_name"),
        authorized_by=data.get("authorized_by_name"),
        canceled_at=_format_datetime(data.get("canceled_at")),
        cancellation_reason=data.get("cancellation_reason") or None,
        items=items,
    )


def _sale_item_from_api(data: dict) -> dict:
    quantity = float(data.get("quantity") or 0)
    if quantity.is_integer():
        quantity = int(quantity)

    return {
        "id": data.get("product_id") or data.get("id"),
        "name": data.get("product_name") or "",
        "quantity": quantity,
        "price": float(data.get("unit_price") or 0),
    }


def _payment_method_to_api(value: str) -> str:
    normalized = (value or "").strip().lower()
    mapping = {
        "pix": "pix",
        "dinheiro": "dinheiro",
        "cartao": "cartao",
        "cartão": "cartao",
        "boleto": "boleto",
    }
    return mapping.get(normalized, normalized)


def _payment_method_label(value: str | None) -> str:
    mapping = {
        "pix": "Pix",
        "dinheiro": "Dinheiro",
        "cartao": "Cartao",
        "boleto": "Boleto",
    }
    return mapping.get(value or "", value or "")


def _format_datetime(value: str | None) -> str:
    if not value:
        return ""

    try:
        normalized = value.replace("Z", "+00:00")
        return datetime.fromisoformat(normalized).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return value


sale_service = SaleService()
