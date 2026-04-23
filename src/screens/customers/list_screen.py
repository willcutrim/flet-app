import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.feedback.toast_message import show_toast
from components.fields.search_field import search_field
from components.layout.page_header import page_header
from components.tables.data_table import data_table_viewport
from core.routes import (
    CUSTOMER_DETAIL_ROUTE,
    CUSTOMER_EDIT_ROUTE,
    CUSTOMER_FORM_ROUTE,
    navigate,
)
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.customer_dto import CustomerDTO
from state.customer_state import customer_state


def customer_list_screen(page: ft.Page) -> ft.Control:
    customer_rows = ft.Column(spacing=8)

    def refresh_customers(search_term: str = ""):
        filtered_customers = customer_state.load_customers(search_term)

        customer_rows.controls.clear()

        if not filtered_customers:
            customer_rows.controls.append(
                empty_state(
                    title="Nenhum cliente encontrado",
                    message="Tente buscar por nome, telefone ou email.",
                )
            )
            return

        customer_rows.controls.append(_customer_table_header())

        for customer in filtered_customers:
            customer_rows.controls.append(_customer_row(page, customer, refresh_customers))

    def handle_search(event):
        refresh_customers(event.control.value or "")
        page.update()

    refresh_customers()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title="Clientes",
                subtitle="Consulte e organize os clientes da loja.",
                actions=[
                    primary_button(
                        "Novo cliente",
                        icon=ft.Icons.ADD,
                        on_click=lambda _: navigate(page, CUSTOMER_FORM_ROUTE),
                    ),
                ],
            ),
            search_field(
                hint_text="Buscar por nome, telefone ou email...",
                on_change=handle_search,
            ),
            section_card(
                title="Lista de clientes",
                subtitle="Clientes carregados da API. Fallback local temporario se a API estiver indisponivel.",
                content=data_table_viewport(page, customer_rows, min_width=960),
            ),
        ],
    )


def _customer_table_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Cliente", 3, muted=True),
                _cell("Telefone", 2, muted=True),
                _cell("Email", 3, muted=True),
                _cell("CPF/CNPJ", 2, muted=True),
                _cell("Status", 1, muted=True),
                _cell("Acoes", 3, muted=True),
            ],
        ),
    )


def _customer_row(page: ft.Page, customer: CustomerDTO, refresh_customers) -> ft.Control:
    def inactivate(_):
        result = customer_state.inactivate_customer(customer.id)
        if not result["success"]:
            show_toast(page, result["error"], "error")
            page.update()
            return

        refresh_customers()
        show_toast(page, "Cliente inativado com sucesso.", "warning")
        page.update()

    def activate(_):
        result = customer_state.activate_customer(customer.id)
        if not result["success"]:
            show_toast(page, result["error"], "error")
            page.update()
            return

        refresh_customers()
        show_toast(page, "Cliente ativado com sucesso.", "success")
        page.update()

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _cell(customer.name, 3, weight=ft.FontWeight.W_600),
                _cell(customer.phone, 2, color=theme_color("text_secondary")),
                _cell(customer.email, 3, color=theme_color("text_secondary")),
                _cell(customer.document, 2, color=theme_color("text_secondary")),
                ft.Container(expand=1, content=_status_badge(customer.active)),
                ft.Container(
                    expand=3,
                    content=ft.Row(
                        spacing=6,
                        controls=[
                            _action_button(
                                "Ver",
                                lambda _: navigate(
                                    page, f"{CUSTOMER_DETAIL_ROUTE}/{customer.id}"
                                ),
                            ),
                            _action_button(
                                "Editar",
                                lambda _: navigate(
                                    page, f"{CUSTOMER_EDIT_ROUTE}/{customer.id}"
                                ),
                            ),
                            _action_button(
                                "Inativar" if customer.active else "Ativar",
                                inactivate if customer.active else activate,
                                color=theme_color("error") if customer.active else theme_color("success"),
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )


def _cell(
    text: str,
    expand: int,
    color: str | None = None,
    weight=None,
    muted: bool = False,
) -> ft.Control:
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
        content=ft.Text(
            label,
            size=12,
            weight=ft.FontWeight.W_600,
            color=theme_color("text_primary"),
        ),
    )


def _action_button(label: str, on_click, color: str | None = None, disabled: bool = False) -> ft.Control:
    return ft.Button(
        content=label,
        height=34,
        disabled=disabled,
        bgcolor=color,
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
        ),
        on_click=on_click,
    )
