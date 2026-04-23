import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.feedback.toast_message import show_toast
from components.fields.search_field import search_field
from components.layout.page_header import page_header
from components.tables.data_table import data_table_viewport
from core.routes import (
    PRODUCT_DETAIL_ROUTE,
    PRODUCT_EDIT_ROUTE,
    PRODUCT_FORM_ROUTE,
    navigate,
)
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.product_dto import ProductDTO
from state.product_state import product_state


def product_list_screen(page: ft.Page) -> ft.Control:
    product_rows = ft.Column(spacing=8)

    def refresh_products(search_term: str = ""):
        filtered_products = product_state.load_products(search_term)

        product_rows.controls.clear()

        if not filtered_products:
            product_rows.controls.append(
                empty_state(
                    title="Nenhum produto encontrado",
                    message="Tente buscar por nome, SKU ou categoria.",
                )
            )
            return

        product_rows.controls.append(_product_table_header())

        for product in filtered_products:
            product_rows.controls.append(_product_row(page, product, refresh_products))

    def handle_search(event):
        refresh_products(event.control.value or "")
        page.update()

    refresh_products()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title="Produtos",
                subtitle="Gerencie o catalogo de produtos da loja.",
                actions=[
                    primary_button(
                        "Novo produto",
                        icon=ft.Icons.ADD,
                        on_click=lambda _: navigate(page, PRODUCT_FORM_ROUTE),
                    ),
                ],
            ),
            search_field(
                hint_text="Buscar por nome, SKU ou categoria...",
                on_change=handle_search,
            ),
            section_card(
                title="Lista de produtos",
                subtitle="Produtos carregados da API. Fallback local temporario se a API estiver indisponivel.",
                content=data_table_viewport(page, product_rows, min_width=1080),
            ),
        ],
    )


def _product_table_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Produto", 3, muted=True),
                _cell("SKU", 1, muted=True),
                _cell("Categoria", 2, muted=True),
                _cell("Preco", 1, muted=True),
                _cell("Estoque", 1, muted=True),
                _cell("Alerta", 2, muted=True),
                _cell("Status", 1, muted=True),
                _cell("Acoes", 3, muted=True),
            ],
        ),
    )


def _product_row(page: ft.Page, product: ProductDTO, refresh_products) -> ft.Control:
    def inactivate(_):
        result = product_state.inactivate_product(product.id)
        if not result["success"]:
            show_toast(page, result["error"], "error")
            page.update()
            return

        refresh_products()
        show_toast(page, "Produto inativado com sucesso.", "warning")
        page.update()

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _cell(product.name, 3, weight=ft.FontWeight.W_600),
                _cell(product.sku, 1, color=theme_color("text_secondary")),
                _cell(product.category, 2, color=theme_color("text_secondary")),
                _cell(_format_money(product.sale_price), 1, weight=ft.FontWeight.W_600),
                _cell(str(product.stock), 1, color=theme_color("text_secondary")),
                ft.Container(expand=2, content=_stock_badge(product.stock)),
                ft.Container(expand=1, content=_status_badge(product.active)),
                ft.Container(
                    expand=3,
                    content=ft.Row(
                        spacing=6,
                        controls=[
                            _action_button(
                                "Ver",
                                lambda _: navigate(
                                    page, f"{PRODUCT_DETAIL_ROUTE}/{product.id}"
                                ),
                            ),
                            _action_button(
                                "Editar",
                                lambda _: navigate(
                                    page, f"{PRODUCT_EDIT_ROUTE}/{product.id}"
                                ),
                            ),
                            _action_button(
                                "Inativar" if product.active else "Inativo",
                                inactivate,
                                color=theme_color("error"),
                                disabled=not product.active,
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


def _stock_badge(stock: int) -> ft.Control:
    if stock == 0:
        return _badge("Sem estoque", theme_color("error"))

    if stock <= 5:
        return _badge("Estoque baixo", theme_color("warning"))

    return _badge("Normal", theme_color("success"))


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


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
