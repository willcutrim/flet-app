import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.layout.page_container import responsive_info_row
from components.layout.page_header import page_header
from core.routes import CUSTOMER_EDIT_ROUTE, CUSTOMERS_ROUTE, navigate
from core.theme import theme_color
from models.dto.customer_dto import CustomerDTO


def customer_detail_screen(page: ft.Page, customer: CustomerDTO | None) -> ft.Control:
    if customer is None:
        return empty_state(
            title="Cliente nao encontrado",
            message="Volte para a lista e selecione um cliente valido.",
            action=primary_button(
                "Voltar para clientes",
                on_click=lambda _: navigate(page, CUSTOMERS_ROUTE),
            ),
        )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title=customer.name,
                subtitle="Detalhes do cliente cadastrado.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, CUSTOMERS_ROUTE),
                    ),
                    primary_button(
                        "Editar cliente",
                        icon=ft.Icons.EDIT,
                        on_click=lambda _: navigate(
                            page, f"{CUSTOMER_EDIT_ROUTE}/{customer.id}"
                        ),
                    ),
                ],
            ),
            section_card(
                title="Dados do cliente",
                content=[
                    _info_row(page, "Telefone", customer.phone),
                    _info_row(page, "Email", customer.email),
                    _info_row(page, "CPF/CNPJ", customer.document),
                    _info_row(page, "Data de nascimento", customer.birth_date or "-"),
                    _info_row(page, "Status", "Ativo" if customer.active else "Inativo"),
                ],
            ),
            section_card(
                title="Observacoes",
                content=ft.Text(
                    customer.notes or "Sem observacoes cadastradas.",
                    size=14,
                    color=theme_color("text_secondary"),
                ),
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
