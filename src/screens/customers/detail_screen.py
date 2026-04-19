import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.empty_state import EmptyState
from components.layout.page_header import PageHeader
from core.routes import CUSTOMER_EDIT_ROUTE, CUSTOMERS_ROUTE, navigate
from core.theme import theme_color
from models.dto.customer_dto import CustomerDTO


def CustomerDetailScreen(page: ft.Page, customer: CustomerDTO | None) -> ft.Control:
    if customer is None:
        return EmptyState(
            title="Cliente nao encontrado",
            message="Volte para a lista e selecione um cliente valido.",
            action=PrimaryButton(
                "Voltar para clientes",
                on_click=lambda _: navigate(page, CUSTOMERS_ROUTE),
            ),
        )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title=customer.name,
                subtitle="Detalhes do cliente cadastrado.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, CUSTOMERS_ROUTE),
                    ),
                    PrimaryButton(
                        "Editar cliente",
                        icon=ft.Icons.EDIT,
                        on_click=lambda _: navigate(
                            page, f"{CUSTOMER_EDIT_ROUTE}/{customer.id}"
                        ),
                    ),
                ],
            ),
            SectionCard(
                title="Dados do cliente",
                content=[
                    _info_row("Telefone", customer.phone),
                    _info_row("Email", customer.email),
                    _info_row("CPF/CNPJ", customer.document),
                    _info_row("Data de nascimento", customer.birth_date or "-"),
                    _info_row("Status", "Ativo" if customer.active else "Inativo"),
                ],
            ),
            SectionCard(
                title="Observacoes",
                content=ft.Text(
                    customer.notes or "Sem observacoes cadastradas.",
                    size=14,
                    color=theme_color("text_secondary"),
                ),
            ),
        ],
    )


def _info_row(label: str, value: str) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Container(
                width=180,
                content=ft.Text(label, size=13, color=theme_color("text_muted")),
            ),
            ft.Text(
                value,
                size=14,
                weight=ft.FontWeight.W_600,
                color=theme_color("text_primary"),
            ),
        ],
    )
