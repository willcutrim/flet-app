import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.empty_state import EmptyState
from components.layout.page_header import PageHeader
from core.routes import PRODUCT_EDIT_ROUTE, PRODUCTS_ROUTE, navigate
from core.theme import theme_color
from models.dto.product_dto import ProductDTO


def ProductDetailScreen(page: ft.Page, product: ProductDTO | None) -> ft.Control:
    if product is None:
        return EmptyState(
            title="Produto nao encontrado",
            message="Volte para a lista e selecione um produto valido.",
            action=PrimaryButton(
                "Voltar para produtos",
                on_click=lambda _: navigate(page, PRODUCTS_ROUTE),
            ),
        )

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title=product.name,
                subtitle="Detalhes do produto cadastrado.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, PRODUCTS_ROUTE),
                    ),
                    PrimaryButton(
                        "Editar produto",
                        icon=ft.Icons.EDIT,
                        on_click=lambda _: navigate(
                            page, f"{PRODUCT_EDIT_ROUTE}/{product.id}"
                        ),
                    ),
                ],
            ),
            SectionCard(
                title="Informacoes comerciais",
                content=[
                    _info_row("SKU", product.sku),
                    _info_row("Categoria", product.category),
                    _info_row("Preco de venda", _format_money(product.sale_price)),
                    _info_row("Preco de custo", _format_money(product.cost_price)),
                    _info_row("Estoque", str(product.stock)),
                    _info_row("Unidade", product.unit),
                    _info_row("Alerta de estoque", _stock_label(product.stock)),
                    _info_row("Status", "Ativo" if product.active else "Inativo"),
                ],
            ),
            SectionCard(
                title="Descricao",
                content=ft.Text(
                    product.description or "Sem descricao cadastrada.",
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


def _stock_label(stock: int) -> str:
    if stock == 0:
        return "Sem estoque"

    if stock <= 5:
        return "Estoque baixo"

    return "Normal"


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
