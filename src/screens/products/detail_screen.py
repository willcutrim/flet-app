import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.feedback.empty_state import empty_state
from components.layout.page_container import responsive_info_row
from components.layout.page_header import page_header
from core.routes import PRODUCT_EDIT_ROUTE, PRODUCTS_ROUTE, navigate
from core.theme import theme_color
from models.dto.product_dto import ProductDTO


def product_detail_screen(page: ft.Page, product: ProductDTO | None) -> ft.Control:
    if product is None:
        return empty_state(
            title="Produto nao encontrado",
            message="Volte para a lista e selecione um produto valido.",
            action=primary_button(
                "Voltar para produtos",
                on_click=lambda _: navigate(page, PRODUCTS_ROUTE),
            ),
        )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title=product.name,
                subtitle="Detalhes do produto cadastrado.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, PRODUCTS_ROUTE),
                    ),
                    primary_button(
                        "Editar produto",
                        icon=ft.Icons.EDIT,
                        on_click=lambda _: navigate(
                            page, f"{PRODUCT_EDIT_ROUTE}/{product.id}"
                        ),
                    ),
                ],
            ),
            section_card(
                title="Informacoes comerciais",
                content=[
                    _info_row(page, "SKU", product.sku),
                    _info_row(page, "Categoria", product.category),
                    _info_row(page, "Preco de venda", _format_money(product.sale_price)),
                    _info_row(page, "Preco de custo", _format_money(product.cost_price)),
                    _info_row(page, "Estoque", str(product.stock)),
                    _info_row(page, "Unidade", product.unit),
                    _info_row(page, "Alerta de estoque", _stock_label(product.stock)),
                    _info_row(page, "Status", "Ativo" if product.active else "Inativo"),
                ],
            ),
            section_card(
                title="Descricao",
                content=ft.Text(
                    product.description or "Sem descricao cadastrada.",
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


def _stock_label(stock: int) -> str:
    if stock == 0:
        return "Sem estoque"

    if stock <= 5:
        return "Estoque baixo"

    return "Normal"


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
