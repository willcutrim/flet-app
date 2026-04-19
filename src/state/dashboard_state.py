from services.api_client import ApiClientError
from services.dashboard_service import dashboard_service


class DashboardState:
    def __init__(self):
        self.kpis = {}
        self.sales_by_day = []
        self.sales_by_payment_method = []
        self.sales_trend = []
        self.recent_sales = []
        self.low_stock_products = []
        self.last_error = None

    def load_dashboard(self) -> dict:
        try:
            payload = dashboard_service.get_summary()
            self.last_error = None
        except ApiClientError as exc:
            self.last_error = exc.message
            return self.snapshot()

        self._apply_payload(payload)
        return self.snapshot()

    def snapshot(self) -> dict:
        return {
            "kpis": self.kpis,
            "sales_by_day": self.sales_by_day,
            "sales_by_payment_method": self.sales_by_payment_method,
            "sales_trend": self.sales_trend,
            "recent_sales": self.recent_sales,
            "low_stock_products": self.low_stock_products,
            "last_error": self.last_error,
        }

    def metric_cards(self) -> list[dict]:
        return [
            {
                "key": "sales_today",
                "title": "Vendas hoje",
                "value": _format_money(self._kpi_value("sales_today")),
                "description": self._kpi_description("sales_today"),
            },
            {
                "key": "products_count",
                "title": "Produtos cadastrados",
                "value": str(int(self._kpi_value("products_count"))),
                "description": self._kpi_description("products_count"),
            },
            {
                "key": "customers_count",
                "title": "Clientes cadastrados",
                "value": str(int(self._kpi_value("customers_count"))),
                "description": self._kpi_description("customers_count"),
            },
            {
                "key": "average_ticket",
                "title": "Ticket medio",
                "value": _format_money(self._kpi_value("average_ticket")),
                "description": self._kpi_description("average_ticket"),
            },
            {
                "key": "canceled_sales_count",
                "title": "Vendas canceladas",
                "value": str(int(self._kpi_value("canceled_sales_count"))),
                "description": self._kpi_description("canceled_sales_count"),
            },
        ]

    def _apply_payload(self, payload: dict):
        self.kpis = _safe_dict(payload.get("kpis"))
        self.sales_by_day = _safe_list(payload.get("sales_by_day"))
        self.sales_by_payment_method = _safe_list(
            payload.get("sales_by_payment_method")
        )
        self.sales_trend = _safe_list(payload.get("sales_trend"))
        self.recent_sales = _safe_list(payload.get("recent_sales"))
        self.low_stock_products = _safe_list(payload.get("low_stock_products"))

    def _kpi_value(self, key: str) -> float:
        item = self.kpis.get(key, self.kpis.get(_legacy_kpi_key(key), {}))
        if isinstance(item, dict):
            return _safe_float(item.get("value"))
        return _safe_float(item)

    def _kpi_description(self, key: str) -> str:
        item = self.kpis.get(key, self.kpis.get(_legacy_kpi_key(key), {}))
        if isinstance(item, dict):
            return item.get("description") or ""
        return ""


def _safe_dict(value) -> dict:
    return value if isinstance(value, dict) else {}


def _safe_list(value) -> list:
    return value if isinstance(value, list) else []


def _safe_float(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0


def _legacy_kpi_key(key: str) -> str:
    legacy_keys = {
        "canceled_sales_count": "canceled_sales",
    }
    return legacy_keys.get(key, key)


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"


dashboard_state = DashboardState()
