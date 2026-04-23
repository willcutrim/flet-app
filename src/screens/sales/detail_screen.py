import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.layout.page_container import responsive_info_row
from components.layout.page_header import page_header
from components.tables.data_table import data_table_viewport
from core.routes import SALES_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from core.permissions import can_cancel_sale
from models.dto.sale_dto import SaleDTO
from screens.sales.cancel_flow import open_cancel_sale_dialog


def sale_detail_screen(page: ft.Page, sale: SaleDTO | None) -> ft.Control:
    if sale is None:
        return empty_state(
            title="Venda nao encontrada",
            message="Volte para a lista e selecione uma venda valida.",
            action=primary_button("Voltar para vendas", on_click=lambda _: navigate(page, SALES_ROUTE)),
        )

    status_value = ft.Text(
        sale.status.capitalize(),
        size=14,
        weight=ft.FontWeight.W_600,
        color=theme_color("text_primary"),
    )
    status_text = ft.Text(value="", size=14, color=theme_color("text_muted"), visible=False)
    cancellation_reason_value = ft.Text(
        sale.cancellation_reason or "-",
        size=14,
        weight=ft.FontWeight.W_600,
        color=theme_color("text_primary"),
    )
    canceled_by_value = ft.Text(
        sale.canceled_by or "-",
        size=14,
        weight=ft.FontWeight.W_600,
        color=theme_color("text_primary"),
    )
    authorized_by_value = ft.Text(
        sale.authorized_by or "-",
        size=14,
        weight=ft.FontWeight.W_600,
        color=theme_color("text_primary"),
    )
    canceled_at_value = ft.Text(
        sale.canceled_at or "-",
        size=14,
        weight=ft.FontWeight.W_600,
        color=theme_color("text_primary"),
    )
    cancellation_card = section_card(
        title="Cancelamento",
        content=[
            _info_control_row(page, "Motivo", cancellation_reason_value),
            _info_control_row(page, "Cancelado por", canceled_by_value),
            _info_control_row(page, "Autorizado por", authorized_by_value),
            _info_control_row(page, "Cancelado em", canceled_at_value),
        ],
    )
    cancellation_card.visible = sale.status == "cancelada"

    def handle_cancel_success():
        status_text.value = "Venda cancelada com sucesso."
        status_text.color = theme_color("error")
        status_value.value = sale.status.capitalize()
        cancellation_reason_value.value = sale.cancellation_reason or "-"
        canceled_by_value.value = sale.canceled_by or "-"
        authorized_by_value.value = sale.authorized_by or "-"
        canceled_at_value.value = sale.canceled_at or "-"
        cancellation_card.visible = True
        status_text.visible = True
        cancel_button.disabled = True
        page.update()

    cancel_button = ft.Button(
        content="Cancelar venda",
        bgcolor=theme_color("error"),
        color=theme_color("on_error"),
        disabled=sale.status == "cancelada" or not can_cancel_sale(),
        on_click=lambda _: open_cancel_sale_dialog(
            page,
            sale,
            on_success=handle_cancel_success,
        ),
    )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title=sale.code,
                subtitle="Detalhes da venda.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, SALES_ROUTE),
                    ),
                    cancel_button,
                ],
            ),
            section_card(
                title="Dados da venda",
                content=[
                    _info_row(page, "Cliente", sale.customer),
                    _info_row(page, "Operador", sale.operator),
                    _info_row(page, "Data", sale.date),
                    _info_row(page, "Quantidade de itens", str(sale.items_count)),
                    _info_row(page, "Valor total", _format_money(sale.total)),
                    _info_row(page, "Forma de pagamento", sale.payment_method),
                    _info_row(page, "Caixa", sale.cash_register_code or "-"),
                    _info_control_row(page, "Status", status_value),
                    status_text,
                ],
            ),
            cancellation_card,
            section_card(
                title="Itens da venda",
                content=[
                    data_table_viewport(
                        page,
                        ft.Column(
                            spacing=8,
                            controls=[
                                _items_header(),
                                *[_item_row(item) for item in sale.items],
                            ],
                        ),
                        min_width=640,
                    ),
                ],
            ),
        ],
    )


def _info_row(page: ft.Page, label: str, value: str) -> ft.Control:
    return _info_control_row(
        page,
        label,
        ft.Text(value, size=14, weight=ft.FontWeight.W_600, color=theme_color("text_primary")),
    )


def _info_control_row(page: ft.Page, label: str, value_control: ft.Control) -> ft.Control:
    return responsive_info_row(page, label, value_control)


def _items_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Produto", 3, muted=True),
                _cell("Qtd.", 1, muted=True),
                _cell("Unitario", 1, muted=True),
                _cell("Subtotal", 1, muted=True),
            ],
        ),
    )


def _item_row(item: dict) -> ft.Control:
    quantity = item["quantity"]
    price = item["price"]

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell(item["name"], 3, weight=ft.FontWeight.W_600),
                _cell(str(quantity), 1, color=theme_color("text_secondary")),
                _cell(_format_money(price), 1, color=theme_color("text_secondary")),
                _cell(_format_money(price * quantity), 1, weight=ft.FontWeight.W_600),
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


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
