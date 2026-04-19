from models.dto.user_dto import UserDTO

MOCK_USERS = [
    UserDTO(1, "Admin Sistema", "admin@sistema.com", "(85) 99999-0001", "admin", True),
    UserDTO(2, "Carla Gerente", "carla@sistema.com", "(85) 99999-0002", "gerente", True),
    UserDTO(3, "Rafael Caixa", "rafael@sistema.com", "(85) 99999-0003", "vendedor/caixa", True),
    UserDTO(4, "Bianca Vendas", "bianca@sistema.com", "(85) 99999-0004", "vendedor/caixa", False),
]


def get_user_by_id(user_id: int) -> UserDTO | None:
    for user in MOCK_USERS:
        if user.id == user_id:
            return user

    return None
