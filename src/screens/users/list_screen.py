import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.feedback.toast_message import show_toast
from components.fields.search_field import search_field
from components.layout.page_header import page_header
from components.tables.data_table import data_table_viewport
from core.routes import USER_DETAIL_ROUTE, USER_EDIT_ROUTE, USER_FORM_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.user_dto import UserDTO
from state.user_state import user_state


def user_list_screen(page: ft.Page) -> ft.Control:
    user_rows = ft.Column(spacing=8)

    def refresh_users(search_term: str = ""):
        filtered_users = user_state.load_users(search_term)

        user_rows.controls.clear()

        if not filtered_users:
            user_rows.controls.append(
                empty_state(
                    title="Nenhum usuario encontrado",
                    message="Tente buscar por nome, email, telefone ou perfil.",
                )
            )
            return

        user_rows.controls.append(_user_table_header())

        for user in filtered_users:
            user_rows.controls.append(_user_row(page, user, refresh_users))

    def handle_search(event):
        refresh_users(event.control.value or "")
        page.update()

    refresh_users()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title="Usuarios",
                subtitle="Gerencie usuarios da loja e seus perfis de acesso.",
                actions=[
                    primary_button(
                        "Novo usuario",
                        icon=ft.Icons.ADD,
                        on_click=lambda _: navigate(page, USER_FORM_ROUTE),
                    ),
                ],
            ),
            search_field(
                hint_text="Buscar por nome, email, telefone ou perfil...",
                on_change=handle_search,
            ),
            section_card(
                title="Lista de usuarios",
                subtitle="Usuarios carregados da API conforme permissao do perfil.",
                content=data_table_viewport(page, user_rows, min_width=980),
            ),
        ],
    )


def _user_table_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Nome", 3, muted=True),
                _cell("Email", 3, muted=True),
                _cell("Telefone", 2, muted=True),
                _cell("Perfil", 2, muted=True),
                _cell("Status", 1, muted=True),
                _cell("Acoes", 3, muted=True),
            ],
        ),
    )


def _user_row(page: ft.Page, user: UserDTO, refresh_users) -> ft.Control:
    def inactivate(_):
        result = user_state.inactivate_user(user.id)
        if not result["success"]:
            show_toast(page, result["error"], "error")
            page.update()
            return

        refresh_users()
        show_toast(page, "Usuario inativado com sucesso.", "warning")
        page.update()

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _cell(user.name, 3, weight=ft.FontWeight.W_600),
                _cell(user.email, 3, color=theme_color("text_secondary")),
                _cell(user.phone, 2, color=theme_color("text_secondary")),
                _cell(user.role, 2, color=theme_color("text_secondary")),
                ft.Container(expand=1, content=_status_badge(user.active)),
                ft.Container(
                    expand=3,
                    content=ft.Row(
                        spacing=6,
                        controls=[
                            _action_button(
                                "Ver",
                                lambda _: navigate(page, f"{USER_DETAIL_ROUTE}/{user.id}"),
                            ),
                            _action_button(
                                "Editar",
                                lambda _: navigate(page, f"{USER_EDIT_ROUTE}/{user.id}"),
                            ),
                            _action_button(
                                "Inativar" if user.active else "Inativo",
                                inactivate,
                                color=theme_color("error"),
                                disabled=not user.active,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )


def _cell(text: str, expand: int, color: str | None = None, weight=None, muted: bool = False) -> ft.Control:
    return ft.Container(
        expand=expand,
        content=ft.Text(
            text,
            size=12 if muted else 13,
            weight=ft.FontWeight.W_600 if muted else weight,
            color=theme_color("text_muted") if muted else color or theme_color("text_primary"),
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
    )


def _status_badge(active: bool) -> ft.Control:
    return _badge("Ativo" if active else "Inativo", theme_color("success") if active else theme_color("error"))


def _badge(label: str, color: str) -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=10, vertical=5),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=color,
        content=ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=theme_color("text_primary")),
    )


def _action_button(label: str, on_click, color: str | None = None, disabled: bool = False) -> ft.Control:
    return ft.Button(
        content=label,
        height=34,
        disabled=disabled,
        bgcolor=color,
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD)),
        on_click=on_click,
    )
