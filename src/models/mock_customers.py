from models.dto.customer_dto import CustomerDTO


MOCK_CUSTOMERS = [
    CustomerDTO(
        id=1,
        name="Maria Oliveira",
        phone="(85) 99999-1111",
        email="maria.oliveira@email.com",
        document="123.456.789-01",
        birth_date="12/04/1990",
        notes="Cliente frequente no varejo.",
        active=True,
    ),
    CustomerDTO(
        id=2,
        name="Joao Santos",
        phone="(85) 98888-2222",
        email="joao.santos@email.com",
        document="987.654.321-00",
        birth_date="20/08/1985",
        notes="Prefere contato por WhatsApp.",
        active=True,
    ),
    CustomerDTO(
        id=3,
        name="Mercado Central LTDA",
        phone="(85) 3333-4444",
        email="contato@mercadocentral.com",
        document="12.345.678/0001-99",
        birth_date="",
        notes="Cliente pessoa juridica.",
        active=True,
    ),
    CustomerDTO(
        id=4,
        name="Ana Lima",
        phone="(85) 97777-3333",
        email="ana.lima@email.com",
        document="321.654.987-10",
        birth_date="05/11/1994",
        notes="Cadastro inativo para simulacao.",
        active=False,
    ),
    CustomerDTO(
        id=5,
        name="Pedro Carvalho",
        phone="(85) 96666-4444",
        email="pedro.carvalho@email.com",
        document="456.789.123-55",
        birth_date="17/02/1988",
        notes="Sem observacoes importantes.",
        active=True,
    ),
]


def get_customer_by_id(customer_id: int) -> CustomerDTO | None:
    for customer in MOCK_CUSTOMERS:
        if customer.id == customer_id:
            return customer

    return None
