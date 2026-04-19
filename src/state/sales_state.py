from datetime import datetime

from models.dto.sale_dto import SaleDTO
from models.mock_sales import MOCK_SALES
from services.api_client import ApiClientError
from services.sale_service import sale_service


class SalesState:
    def __init__(self):
        self.sales = list(MOCK_SALES)
        self.last_error = None
        self.using_fallback = True

    def load_sales(self, search: str = "") -> list[SaleDTO]:
        try:
            self.sales = sale_service.list_sales()
            self.last_error = None
            self.using_fallback = False
        except ApiClientError as exc:
            self.last_error = exc.message
            self.using_fallback = True

        return self.search_sales(search)

    def search_sales(self, search: str = "") -> list[SaleDTO]:
        query = search.strip().lower()
        if not query:
            return list(self.sales)

        return [
            sale
            for sale in self.sales
            if query in sale.code.lower()
            or query in sale.customer.lower()
            or query in sale.operator.lower()
            or query in sale.payment_method.lower()
            or query in sale.status.lower()
        ]

    def add_sale(
        self,
        customer: str,
        operator: str,
        items: list[dict],
        payment_method: str,
        cash_register_code: str | None = None,
        customer_id=None,
        cash_register_id=None,
        operator_id=None,
    ) -> dict:
        if cash_register_id or cash_register_code:
            try:
                sale = sale_service.create_sale(
                    cash_register_id=cash_register_id or cash_register_code,
                    customer_id=customer_id,
                    operator_id=operator_id,
                    items=items,
                    payment_method=payment_method,
                )
                self.sales.insert(0, sale)
                self.last_error = None
                self.using_fallback = False
                return {"success": True, "sale": sale, "error": None}
            except ApiClientError as exc:
                self.last_error = exc.message
                if exc.status_code is not None or exc.code == "timeout":
                    return {"success": False, "sale": None, "error": exc.message}

        sale_id = self._next_id()
        total = sum(item["price"] * item["quantity"] for item in items)
        items_count = sum(item["quantity"] for item in items)

        sale = SaleDTO(
            id=sale_id,
            code=f"VEN-{sale_id:04d}",
            customer=customer,
            operator=operator,
            date=datetime.now().strftime("%d/%m/%Y %H:%M"),
            items_count=items_count,
            total=total,
            payment_method=payment_method,
            status="concluida",
            cash_register_code=cash_register_code,
            items=[item.copy() for item in items],
        )
        self.sales.insert(0, sale)
        self.using_fallback = True
        return {"success": True, "sale": sale, "error": None}

    def cancel_sale(
        self,
        sale_id: int,
        reason: str,
        canceled_by: str,
        authorized_by: str | None = None,
    ) -> bool:
        sale = self.get_sale_by_id(sale_id)

        if sale is None or sale.status == "cancelada":
            return False

        try:
            canceled_sale = sale_service.cancel_sale(
                sale_id=sale_id,
                reason=reason,
                authorized_by_id=authorized_by,
            )
            self._upsert(canceled_sale)
            self.last_error = None
            self.using_fallback = False
            return True
        except ApiClientError as exc:
            self.last_error = exc.message
            if exc.status_code is not None or exc.code == "timeout":
                return False

        sale.status = "cancelada"
        sale.canceled_by = canceled_by
        sale.authorized_by = authorized_by
        sale.canceled_at = datetime.now().strftime("%d/%m/%Y %H:%M")
        sale.cancellation_reason = reason
        return True

    def get_sale_by_id(self, sale_id) -> SaleDTO | None:
        for sale in self.sales:
            if str(sale.id) == str(sale_id):
                return sale

        try:
            sale = sale_service.get_sale(sale_id)
            if sale is not None:
                self._upsert(sale)
            self.last_error = None
            self.using_fallback = False
            return sale
        except ApiClientError as exc:
            self.last_error = exc.message

        return None

    def get_sale_by_code(self, code: str) -> SaleDTO | None:
        normalized_code = code.strip().lower()

        for sale in self.sales:
            if sale.code.lower() == normalized_code:
                return sale

        return None

    def get_metrics(self) -> dict:
        completed_sales = [sale for sale in self.sales if sale.status == "concluida"]
        canceled_sales = [sale for sale in self.sales if sale.status == "cancelada"]
        total_sold = sum(sale.total for sale in completed_sales)
        average_ticket = total_sold / len(completed_sales) if completed_sales else 0

        return {
            "sales_count": len(completed_sales),
            "total_sold": total_sold,
            "average_ticket": average_ticket,
            "canceled": len(canceled_sales),
        }

    def _next_id(self) -> int:
        if not self.sales:
            return 1

        numeric_ids = [sale.id for sale in self.sales if isinstance(sale.id, int)]
        if not numeric_ids:
            return 1

        return max(numeric_ids) + 1

    def _upsert(self, sale: SaleDTO):
        for index, current in enumerate(self.sales):
            if str(current.id) == str(sale.id):
                self.sales[index] = sale
                return

        self.sales.insert(0, sale)


sales_state = SalesState()
