from dataclasses import dataclass
from datetime import datetime

from services.api_client import ApiClientError
from services.cash_register_service import cash_register_service, parse_api_datetime
from state.auth_state import auth_state


DATE_FORMAT = "%d/%m/%Y"
DATETIME_FORMAT = "%d/%m/%Y %H:%M"


@dataclass
class CashRegister:
    id: int
    code: str
    operator: str
    opened_at: str
    initial_amount: float
    status: str
    closed_at: str | None = None
    total_sold: float = 0
    sales_count: int = 0
    amount_reported: float | None = None
    notes: str = ""


class CashRegisterState:
    def __init__(self):
        self.current_cash_register = None
        self.last_error = None
        self.using_fallback = True
        self.history = [
            CashRegister(
                id=1,
                code="CX-0001",
                operator="Admin Sistema",
                opened_at="17/04/2026 08:00",
                initial_amount=150,
                status="fechado",
                closed_at="17/04/2026 18:10",
                total_sold=1240.5,
                sales_count=18,
                amount_reported=1390.5,
                notes="Fechamento sem divergencia.",
            ),
            CashRegister(
                id=2,
                code="CX-0002",
                operator="Carla Gerente",
                opened_at="18/04/2026 08:15",
                initial_amount=200,
                status="fechado",
                closed_at="18/04/2026 18:30",
                total_sold=982.75,
                sales_count=14,
                amount_reported=1180,
                notes="Diferenca informada para conferencia posterior.",
            ),
        ]

    def open_cash_register(self, operator: str, initial_amount: float) -> dict:
        if self.is_open():
            return {
                "success": True,
                "cash_register": self.current_cash_register,
                "error": None,
            }

        try:
            cash_register = _cash_register_from_api(
                cash_register_service.open_cash_register(
                    initial_amount=initial_amount,
                    operator_id=_current_operator_id(),
                )
            )
            self.current_cash_register = cash_register
            self.history.append(cash_register)
            self.last_error = None
            self.using_fallback = False
            return {"success": True, "cash_register": cash_register, "error": None}
        except ApiClientError as exc:
            self.last_error = exc.message
            if exc.status_code is not None or exc.code == "timeout":
                return {"success": False, "cash_register": None, "error": exc.message}

        cash_register_id = self._next_id()
        cash_register = CashRegister(
            id=cash_register_id,
            code=f"CX-{cash_register_id:04d}",
            operator=operator,
            opened_at=datetime.now().strftime(DATETIME_FORMAT),
            initial_amount=initial_amount,
            status="aberto",
        )
        self.current_cash_register = cash_register
        self.history.append(cash_register)
        self.using_fallback = True
        return {"success": True, "cash_register": cash_register, "error": None}

    def close_current_cash_register(
        self,
        amount_reported: float | None = None,
        notes: str = "",
    ) -> dict:
        if not self.is_open():
            return {
                "success": False,
                "cash_register": None,
                "error": "Nao existe caixa aberto para fechar.",
            }

        cash_register = self.current_cash_register
        checked_amount = (
            amount_reported
            if amount_reported is not None
            else self.get_summary(cash_register)["final_amount"]
        )

        try:
            closed_cash_register = _cash_register_from_api(
                cash_register_service.close_cash_register(
                    cash_register_id=cash_register.id,
                    checked_amount=checked_amount,
                    closing_notes=notes.strip(),
                )
            )
            self._upsert_history(closed_cash_register)
            self.current_cash_register = None
            self.last_error = None
            self.using_fallback = False
            return {
                "success": True,
                "cash_register": closed_cash_register,
                "error": None,
            }
        except ApiClientError as exc:
            self.last_error = exc.message
            if exc.status_code is not None or exc.code == "timeout":
                return {"success": False, "cash_register": None, "error": exc.message}

        cash_register.status = "fechado"
        cash_register.closed_at = datetime.now().strftime(DATETIME_FORMAT)
        cash_register.amount_reported = checked_amount
        cash_register.notes = notes.strip()
        self.current_cash_register = None
        self.using_fallback = True
        return {"success": True, "cash_register": cash_register, "error": None}

    def register_sale(self, total: float):
        if not self.is_open():
            return

        self.current_cash_register.total_sold += total
        self.current_cash_register.sales_count += 1

    def is_open(self) -> bool:
        if self.current_cash_register is None:
            self.get_current()

        return (
            self.current_cash_register is not None
            and self.current_cash_register.status == "aberto"
        )

    def get_current(self) -> CashRegister | None:
        if self.current_cash_register is not None:
            return self.current_cash_register

        try:
            registers = [
                _cash_register_from_api(item)
                for item in cash_register_service.list_cash_registers(status="aberto")
            ]
            self.current_cash_register = registers[0] if registers else None
            for cash_register in registers:
                self._upsert_history(cash_register)
            self.last_error = None
            self.using_fallback = False
        except ApiClientError as exc:
            self.last_error = exc.message
            self.using_fallback = True

        return self.current_cash_register

    def get_history(
        self,
        operator: str = "",
        status: str = "",
        start_date: str = "",
        end_date: str = "",
    ) -> list[CashRegister]:
        try:
            api_registers = [
                _cash_register_from_api(item)
                for item in cash_register_service.list_cash_registers(status=status)
            ]
            self.history = api_registers
            self.current_cash_register = next(
                (item for item in api_registers if item.status == "aberto"),
                self.current_cash_register,
            )
            self.last_error = None
            self.using_fallback = False
        except ApiClientError as exc:
            self.last_error = exc.message
            self.using_fallback = True

        registers = list(reversed(self.history))
        operator_query = operator.strip().lower()
        normalized_status = status.strip().lower()
        start = _parse_date(start_date)
        end = _parse_date(end_date)

        if operator_query:
            registers = [
                cash_register
                for cash_register in registers
                if operator_query in cash_register.operator.lower()
            ]

        if normalized_status and normalized_status != "todos":
            registers = [
                cash_register
                for cash_register in registers
                if cash_register.status == normalized_status
            ]

        if start:
            registers = [
                cash_register
                for cash_register in registers
                if _opened_date(cash_register) >= start
            ]

        if end:
            registers = [
                cash_register
                for cash_register in registers
                if _opened_date(cash_register) <= end
            ]

        return registers

    def get_by_id(self, cash_register_id: int) -> CashRegister | None:
        for cash_register in self.history:
            if str(cash_register.id) == str(cash_register_id):
                return cash_register

        try:
            cash_register = _cash_register_from_api(
                cash_register_service.get_cash_register(cash_register_id)
            )
            self._upsert_history(cash_register)
            self.last_error = None
            self.using_fallback = False
            return cash_register
        except ApiClientError as exc:
            self.last_error = exc.message

        return None

    def get_by_code(self, code: str) -> CashRegister | None:
        normalized_code = code.strip().lower()

        for cash_register in self.history:
            if cash_register.code.lower() == normalized_code:
                return cash_register

        return None

    def get_summary(self, cash_register: CashRegister | None = None) -> dict:
        current = cash_register or self.current_cash_register

        if current is None:
            return {
                "initial_amount": 0,
                "total_sold": 0,
                "sales_count": 0,
                "final_amount": 0,
                "amount_reported": 0,
                "difference": 0,
            }

        final_amount = current.initial_amount + current.total_sold
        amount_reported = current.amount_reported

        return {
            "initial_amount": current.initial_amount,
            "total_sold": current.total_sold,
            "sales_count": current.sales_count,
            "final_amount": final_amount,
            "amount_reported": amount_reported,
            "difference": (amount_reported - final_amount)
            if amount_reported is not None
            else 0,
        }

    def get_detail_summary(self, cash_register: CashRegister) -> dict:
        from state.sales_state import sales_state

        sales_state.load_sales()
        sales = self._linked_sales(cash_register, sales_state.sales)
        completed_sales = [sale for sale in sales if sale.status == "concluida"]
        canceled_sales = [sale for sale in sales if sale.status == "cancelada"]
        payment_totals = {}

        for sale in completed_sales:
            payment_totals[sale.payment_method] = (
                payment_totals.get(sale.payment_method, 0) + sale.total
            )

        summary = self.get_summary(cash_register)
        if sales:
            total_sold = sum(sale.total for sale in completed_sales)
            sales_count = len(completed_sales)
            final_amount = cash_register.initial_amount + total_sold
            amount_reported = cash_register.amount_reported
            summary = {
                "initial_amount": cash_register.initial_amount,
                "total_sold": total_sold,
                "sales_count": sales_count,
                "final_amount": final_amount,
                "amount_reported": amount_reported,
                "difference": (amount_reported - final_amount)
                if amount_reported is not None
                else 0,
            }

        return {
            **summary,
            "canceled_count": len(canceled_sales),
            "payment_totals": payment_totals,
            "sales": sales,
        }

    def get_difference(self, cash_register: CashRegister) -> float:
        return self.get_summary(cash_register)["difference"]

    def _next_id(self) -> int:
        if not self.history:
            return 1

        numeric_ids = [
            cash_register.id
            for cash_register in self.history
            if isinstance(cash_register.id, int)
        ]
        if not numeric_ids:
            return 1

        return max(numeric_ids) + 1

    def _upsert_history(self, cash_register: CashRegister):
        for index, current in enumerate(self.history):
            if str(current.id) == str(cash_register.id):
                self.history[index] = cash_register
                return

        self.history.append(cash_register)

    def _linked_sales(self, cash_register: CashRegister, sales: list) -> list:
        identifiers = {str(cash_register.id), str(cash_register.code)}
        return [
            sale
            for sale in sales
            if str(sale.cash_register_code) in identifiers
        ]


def _cash_register_from_api(data: dict) -> CashRegister:
    cash_register_id = data.get("id")
    code = data.get("code") or f"CX-{str(cash_register_id)[:8]}"

    return CashRegister(
        id=cash_register_id,
        code=code,
        operator=data.get("operator_name") or "",
        opened_at=parse_api_datetime(data.get("opened_at")),
        initial_amount=float(data.get("initial_amount") or 0),
        status=data.get("status") or "aberto",
        closed_at=parse_api_datetime(data.get("closed_at")) or None,
        total_sold=float(data.get("total_sold") or 0),
        sales_count=int(data.get("sales_count") or 0),
        amount_reported=(
            float(data.get("checked_amount"))
            if data.get("checked_amount") is not None
            else None
        ),
        notes=data.get("closing_notes") or "",
    )


def _parse_date(value: str):
    if not value or len(value.strip()) != 10:
        return None

    try:
        return datetime.strptime(value.strip(), DATE_FORMAT).date()
    except ValueError:
        return None


def _opened_date(cash_register: CashRegister):
    return datetime.strptime(cash_register.opened_at, DATETIME_FORMAT).date()


def _current_operator_id() -> str | None:
    user = auth_state.user or {}
    return user.get("id")


cash_register_state = CashRegisterState()
