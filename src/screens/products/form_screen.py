import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.toast_message import show_toast
from components.layout.page_header import PageHeader
from core.routes import PRODUCTS_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.product_dto import ProductDTO
from state.product_state import product_state


def ProductFormScreen(page: ft.Page, product: ProductDTO | None = None) -> ft.Control:
    is_editing = product is not None
    name_field = _text_field("Nome do produto *", value=product.name if product else "")
    description_field = _text_field(
        "Descricao curta",
        multiline=True,
        value=product.description if product else "",
    )
    sku_field = _text_field("Codigo / SKU", value=product.sku if product else "")
    category_field = _text_field("Categoria", value=product.category if product else "")
    sale_price_field = _money_field("Preco de venda *", page)
    cost_price_field = _money_field("Preco de custo", page)
    initial_stock_field = _integer_field("Estoque inicial", page)
    unit_field = _text_field("Unidade", value=product.unit if product else "")

    if product:
        sale_price_field.value = _format_money_value(product.sale_price)
        cost_price_field.value = _format_money_value(product.cost_price)
        initial_stock_field.value = str(product.stock)

    active_switch = ft.Switch(
        label="Produto ativo",
        value=product.active if product else True,
        active_color=theme_color("primary"),
        label_text_style=ft.TextStyle(color=theme_color("text_primary")),
    )
    status_text = ft.Text(value="", size=14, color=theme_color("text_muted"), visible=False)

    def show_status(message: str, color: str):
        status_text.value = message
        status_text.color = color
        status_text.visible = True
        show_toast(page, message, "error" if color == theme_color("error") else "success")
        page.update()

    def handle_save(_):
        if not name_field.value or not name_field.value.strip():
            show_status("Informe o nome do produto.", theme_color("error"))
            return

        if not sale_price_field.value or not sale_price_field.value.strip():
            show_status("Informe o preco de venda.", theme_color("error"))
            return

        if _parse_number(sale_price_field.value) is None:
            show_status("Preco de venda deve ser um numero valido.", theme_color("error"))
            return

        if cost_price_field.value and _parse_number(cost_price_field.value) is None:
            show_status("Preco de custo deve ser um numero valido.", theme_color("error"))
            return

        if initial_stock_field.value and _parse_number(initial_stock_field.value) is None:
            show_status("Estoque inicial deve ser um numero valido.", theme_color("error"))
            return

        product_data = {
            "name": name_field.value.strip(),
            "description": description_field.value.strip(),
            "sku": sku_field.value.strip(),
            "category": category_field.value.strip(),
            "sale_price": _parse_number(sale_price_field.value) or 0,
            "cost_price": _parse_number(cost_price_field.value or "0") or 0,
            "stock": int(_parse_number(initial_stock_field.value or "0") or 0),
            "unit": unit_field.value.strip(),
            "active": bool(active_switch.value),
        }

        result = product_state.save_product(
            product_data,
            product_id=product.id if product else None,
        )

        if not result["success"]:
            show_status(result["error"], theme_color("error"))
            return

        show_status(
            "Produto atualizado com sucesso." if is_editing else "Produto criado com sucesso.",
            theme_color("text_muted"),
        )
        navigate(page, PRODUCTS_ROUTE)

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title="Editar produto" if is_editing else "Novo produto",
                subtitle=(
                    "Atualize os dados do produto."
                    if is_editing
                    else "Cadastre os dados basicos do produto para venda."
                ),
            ),
            SectionCard(
                title="Dados do produto",
                subtitle="Campos marcados com * sao obrigatorios.",
                content=[
                    _field_row(name_field, sku_field),
                    description_field,
                    _field_row(category_field, unit_field),
                    _field_row(sale_price_field, cost_price_field),
                    _field_row(initial_stock_field, active_switch),
                    status_text,
                    _actions(
                        on_save=handle_save,
                        on_cancel=lambda _: navigate(page, PRODUCTS_ROUTE),
                    ),
                ],
            ),
        ],
    )


def _text_field(
    label: str,
    multiline: bool = False,
    keyboard_type: ft.KeyboardType = ft.KeyboardType.TEXT,
    input_filter=None,
    on_change=None,
    value: str = "",
) -> ft.TextField:
    return ft.TextField(
        value=value,
        label=label,
        keyboard_type=keyboard_type,
        multiline=multiline,
        min_lines=3 if multiline else None,
        max_lines=3 if multiline else 1,
        input_filter=input_filter,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
        on_change=on_change,
    )


def _money_field(label: str, page: ft.Page) -> ft.TextField:
    return _text_field(
        label,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=lambda event: _apply_mask(
            event,
            _format_money_input(event.control.value),
            page,
        ),
    )


def _integer_field(label: str, page: ft.Page) -> ft.TextField:
    return _text_field(
        label,
        keyboard_type=ft.KeyboardType.NUMBER,
        input_filter=ft.NumbersOnlyInputFilter(),
        on_change=lambda event: _apply_mask(
            event,
            _digits_only(event.control.value),
            page,
        ),
    )


def _field_row(left: ft.Control, right: ft.Control) -> ft.Control:
    return ft.Row(
        spacing=16,
        controls=[
            ft.Container(expand=True, content=left),
            ft.Container(expand=True, content=right),
        ],
    )


def _actions(on_save, on_cancel) -> ft.Control:
    return ft.Row(
        spacing=12,
        alignment=ft.MainAxisAlignment.END,
        controls=[
            ft.Button(
                content="Cancelar",
                height=44,
                color=theme_color("text_primary"),
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
                ),
                on_click=on_cancel,
            ),
            PrimaryButton("Salvar produto", icon=ft.Icons.SAVE, on_click=on_save),
        ],
    )


def _parse_number(value: str) -> float | None:
    try:
        normalized = value.strip().replace(".", "").replace(",", ".")
        return float(normalized)
    except ValueError:
        return None


def _apply_mask(event, value: str, page: ft.Page):
    if event.control.value == value:
        return

    event.control.value = value
    page.update()


def _format_money_input(value: str | None) -> str:
    digits = _digits_only(value)

    if not digits:
        return ""

    amount = int(digits) / 100
    formatted = f"{amount:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return formatted


def _format_money_value(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return formatted


def _digits_only(value: str | None) -> str:
    return "".join(character for character in (value or "") if character.isdigit())
