import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.layout.page_container import responsive_info_row
from components.layout.page_header import page_header
from core.routes import USER_EDIT_ROUTE, USERS_ROUTE, navigate
from core.theme import theme_color
from models.dto.user_dto import UserDTO


def user_detail_screen(page: ft.Page, user: UserDTO | None) -> ft.Control:
    if user is None:
        return empty_state(
            title="Usuario nao encontrado",
            message="Volte para a lista e selecione um usuario valido.",
            action=primary_button("Voltar para usuarios", on_click=lambda _: navigate(page, USERS_ROUTE)),
        )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title=user.name,
                subtitle="Detalhes do usuario do sistema.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, USERS_ROUTE),
                    ),
                    primary_button(
                        "Editar usuario",
                        icon=ft.Icons.EDIT,
                        on_click=lambda _: navigate(page, f"{USER_EDIT_ROUTE}/{user.id}"),
                    ),
                ],
            ),
            section_card(
                title="Dados de acesso",
                content=[
                    _info_row(page, "Email", user.email),
                    _info_row(page, "Telefone", user.phone or "-"),
                    _info_row(page, "Perfil", user.role),
                    _info_row(page, "Status", "Ativo" if user.active else "Inativo"),
                ],
            ),
        ],
    )


def _info_row(page: ft.Page, label: str, value: str) -> ft.Control:
    return responsive_info_row(
        page,
        label,
        ft.Text(
            value,
            size=14,
            weight=ft.FontWeight.W_600,
            color=theme_color("text_primary"),
        ),
    )
