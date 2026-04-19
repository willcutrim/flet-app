from models.dto.product_dto import ProductDTO


MOCK_PRODUCTS = [
    ProductDTO(
        id=1,
        name="Cafe tradicional 500g",
        description="Cafe torrado e moido para venda no varejo.",
        sku="CAF-500",
        category="Mercearia",
        sale_price=18.90,
        cost_price=12.40,
        stock=12,
        unit="un",
        active=True,
    ),
    ProductDTO(
        id=2,
        name="Acucar refinado 1kg",
        description="Acucar refinado pacote de 1kg.",
        sku="ACU-001",
        category="Mercearia",
        sale_price=5.49,
        cost_price=3.60,
        stock=4,
        unit="un",
        active=True,
    ),
    ProductDTO(
        id=3,
        name="Arroz tipo 1 5kg",
        description="Arroz branco tipo 1 pacote de 5kg.",
        sku="ARR-005",
        category="Alimentos",
        sale_price=29.90,
        cost_price=22.50,
        stock=0,
        unit="un",
        active=True,
    ),
    ProductDTO(
        id=4,
        name="Feijao carioca 1kg",
        description="Feijao carioca selecionado pacote de 1kg.",
        sku="FEI-001",
        category="Alimentos",
        sale_price=8.99,
        cost_price=6.20,
        stock=2,
        unit="un",
        active=True,
    ),
    ProductDTO(
        id=5,
        name="Oleo de soja 900ml",
        description="Oleo de soja garrafa 900ml.",
        sku="OLE-900",
        category="Mercearia",
        sale_price=7.89,
        cost_price=5.10,
        stock=18,
        unit="un",
        active=True,
    ),
    ProductDTO(
        id=6,
        name="Detergente neutro 500ml",
        description="Detergente liquido neutro frasco 500ml.",
        sku="DET-500",
        category="Limpeza",
        sale_price=2.79,
        cost_price=1.70,
        stock=7,
        unit="un",
        active=False,
    ),
]


def get_product_by_id(product_id: int) -> ProductDTO | None:
    for product in MOCK_PRODUCTS:
        if product.id == product_id:
            return product

    return None
