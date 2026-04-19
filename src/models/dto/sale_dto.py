from dataclasses import dataclass, field


@dataclass
class SaleDTO:
    id: int
    code: str
    customer: str
    operator: str
    date: str
    items_count: int
    total: float
    payment_method: str
    status: str
    cash_register_code: str | None = None
    canceled_by: str | None = None
    authorized_by: str | None = None
    canceled_at: str | None = None
    cancellation_reason: str | None = None
    items: list[dict] = field(default_factory=list)
