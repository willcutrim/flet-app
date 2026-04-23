import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.cards.stat_card import stat_card
from components.feedback.empty_state import empty_state
from components.fields.search_field import search_field
from components.layout.page_header import page_header
from components.tables.data_table import data_table_viewport
from core.routes import SALE_DETAIL_ROUTE, SALES_PDV_ROUTE, SALES_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.sale_dto import SaleDTO
from screens.sales.cancel_flow import open_cancel_sale_dialog
from core.permissions import can_cancel_sale
from state.sales_state import sales_state


def sale_list_screen(page: ft.Page) -> ft.Control:
    sale_rows = ft.Column(spacing=8)
    metrics_row = ft.ResponsiveRow(spacing=16, run_spacing=16)

    def refresh_sales(search_term: str = ""):
        filtered_sales = sales_state.load_sales(search_term)
        metrics = sales_state.get_metrics()
        metrics_row.controls = [
            ft.Container(
                col={"xs": 12, "sm": 6, "xl": 3},
                content=stat_card(
                    "Vendas",
                    str(metrics["sales_count"]),
                    "Vendas concluidas",
                    ft.Icons.SHOPPING_CART,
                ),
            ),
            ft.Container(
                col={"xs": 12, "sm": 6, "xl": 3},
                content=stat_card(
                    "Total vendido",
                    _format_money(metrics["total_sold"]),
                    "Vendas concluidas",
                    ft.Icons.ATTACH_MONEY,
                ),
            ),
            ft.Container(
                col={"xs": 12, "sm": 6, "xl": 3},
                content=stat_card(
                    "Ticket medio",
                    _format_money(metrics["average_ticket"]),
                    "Media por venda",
                    ft.Icons.BAR_CHART,
                ),
            ),
            ft.Container(
                col={"xs": 12, "sm": 6, "xl": 3},
                content=stat_card(
                    "Canceladas",
                    str(metrics["canceled"]),
                    "Vendas canceladas",
                    ft.Icons.CANCEL,
                ),
            ),
        ]

        sale_rows.controls.clear()

        if not filtered_sales:
            sale_rows.controls.append(
                empty_state(
                    title="Nenhuma venda encontrada",
                    message="Tente buscar por codigo, cliente, operador, pagamento ou status.",
                )
            )
            return

        sale_rows.controls.append(_sale_table_header())

        for sale in filtered_sales:
            sale_rows.controls.append(_sale_row(page, sale))

    def handle_search(event):
        refresh_sales(event.control.value or "")
        page.update()

    refresh_sales()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title="Vendas",
                subtitle="Acompanhe vendas registradas na API e seus status.",
                actions=[
                    primary_button(
                        "Abrir PDV",
                        icon=ft.Icons.SHOPPING_CART,
                        on_click=lambda _: navigate(page, SALES_PDV_ROUTE),
                    )
                ],
            ),
            metrics_row,
            search_field(
                hint_text="Buscar por codigo, cliente, operador, pagamento ou status...",
                on_change=handle_search,
            ),
            section_card(
                title="Lista de vendas",
                subtitle="Historico comercial carregado da API.",
                content=data_table_viewport(page, sale_rows, min_width=1080),
            ),
        ],
    )


def _sale_table_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Codigo", 1, muted=True),
                _cell("Cliente", 2, muted=True),
                _cell("Operador", 2, muted=True),
                _cell("Data", 1, muted=True),
                _cell("Itens", 1, muted=True),
                _cell("Total", 1, muted=True),
                _cell("Pagamento", 2, muted=True),
                _cell("Status", 1, muted=True),
                _cell("Acoes", 2, muted=True),
            ],
        ),
    )


def _sale_row(page: ft.Page, sale: SaleDTO) -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _cell(sale.code, 1, weight=ft.FontWeight.W_600),
                _cell(sale.customer, 2, color=theme_color("text_secondary")),
                _cell(sale.operator, 2, color=theme_color("text_secondary")),
                _cell(sale.date, 1, color=theme_color("text_secondary")),
                _cell(str(sale.items_count), 1, color=theme_color("text_secondary")),
                _cell(_format_money(sale.total), 1, weight=ft.FontWeight.W_600),
                _cell(sale.payment_method, 2, color=theme_color("text_secondary")),
                ft.Container(expand=1, content=_status_badge(sale.status)),
                ft.Container(
                    expand=2,
                    content=ft.Row(
                        spacing=8,
                        controls=[
                            _action_button(
                                "Ver",
                                lambda _: navigate(page, f"{SALE_DETAIL_ROUTE}/{sale.id}"),
                            ),
                            _action_button(
                                "Cancelar",
                                lambda _: open_cancel_sale_dialog(
                                    page,
                                    sale,
                                    on_success=lambda: navigate(page, SALES_ROUTE),
                                ),
                                disabled=sale.status == "cancelada" or not can_cancel_sale(),
                                danger=True,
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


def _status_badge(status: str) -> ft.Control:
    colors = {
        "concluida": theme_color("success"),
        "pendente": theme_color("warning"),
        "cancelada": theme_color("error"),
    }
    return _badge(status.capitalize(), colors.get(status, theme_color("text_muted")))


def _badge(label: str, color: str) -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=10, vertical=5),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=color,
        content=ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=theme_color("text_primary")),
    )


def _action_button(
    label: str,
    on_click,
    disabled: bool = False,
    danger: bool = False,
) -> ft.Control:
    return ft.Button(
        content=label,
        height=34,
        disabled=disabled,
        color=theme_color("error") if danger and not disabled else theme_color("text_primary"),
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD)),
        on_click=on_click,
    )


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
