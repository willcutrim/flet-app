from datetime import datetime

from services.api_client import api_client, response_list, response_object


class CashRegisterService:
    endpoint = "/cash-register/"

    def list_cash_registers(self, status: str = "", operator_id: str = "") -> list[dict]:
        params = {
            "status": status if status and status != "todos" else "",
            "operador": operator_id,
        }
        return response_list(api_client.get(self.endpoint, params=params))

    def get_cash_register(self, cash_register_id) -> dict:
        return response_object(api_client.get(f"{self.endpoint}{cash_register_id}/"))

    def open_cash_register(self, initial_amount: float, operator_id: str | None = None) -> dict:
        data = {"initial_amount": initial_amount}
        if operator_id:
            data["operator_id"] = operator_id

        return response_object(api_client.post(f"{self.endpoint}open/", data=data))

    def close_cash_register(
        self,
        cash_register_id,
        checked_amount: float,
        closing_notes: str = "",
    ) -> dict:
        return response_object(
            api_client.post(
                f"{self.endpoint}close/",
                data={
                    "cash_register_id": str(cash_register_id),
                    "checked_amount": checked_amount,
                    "closing_notes": closing_notes,
                },
            )
        )

def parse_api_datetime(value: str | None) -> str:
    if not value:
        return ""

    try:
        normalized = value.replace("Z", "+00:00")
        return datetime.fromisoformat(normalized).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return value


cash_register_service = CashRegisterService()
