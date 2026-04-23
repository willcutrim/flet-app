import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.empty_state import EmptyState
from components.layout.page_container import ResponsiveInfoRow
from components.layout.page_header import PageHeader
from core.routes import USER_EDIT_ROUTE, USERS_ROUTE, navigate
from core.theme import theme_color
from models.dto.user_dto import UserDTO


def UserDetailScreen(page: ft.Page, user: UserDTO | None) -> ft.Control:
    if user is None:
        return EmptyState(
            title="Usuario nao encontrado",
            message="Volte para a lista e selecione um usuario valido.",
            action=PrimaryButton("Voltar para usuarios", on_click=lambda _: navigate(page, USERS_ROUTE)),
        )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title=user.name,
                subtitle="Detalhes do usuario do sistema.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, USERS_ROUTE),
                    ),
                    PrimaryButton(
                        "Editar usuario",
                        icon=ft.Icons.EDIT,
                        on_click=lambda _: navigate(page, f"{USER_EDIT_ROUTE}/{user.id}"),
                    ),
                ],
            ),
            SectionCard(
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
    return ResponsiveInfoRow(
        page,
        label,
        ft.Text(
            value,
            size=14,
            weight=ft.FontWeight.W_600,
            color=theme_color("text_primary"),
        ),
    )
