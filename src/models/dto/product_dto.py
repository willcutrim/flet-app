from dataclasses import dataclass


@dataclass
class ProductDTO:
    id: int
    name: str
    description: str
    sku: str
    category: str
    sale_price: float
    cost_price: float
    stock: int
    unit: str
    active: bool
