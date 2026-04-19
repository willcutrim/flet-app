import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.empty_state import EmptyState
from components.feedback.toast_message import show_toast
from components.fields.search_field import SearchField
from components.layout.page_header import PageHeader
from core.routes import CASH_REGISTER_ROUTE, SALES_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
    SPACING_MD,
    SPACING_SM,
)
from state.auth_state import auth_state
from state.cart_state import cart_state
from state.cash_register_state import cash_register_state
from state.customer_state import customer_state
from state.product_state import product_state
from state.sales_state import sales_state


PAYMENT_METHODS = ["Pix", "Dinheiro", "Cartao", "Boleto"]
NO_CUSTOMER = "Cliente nao informado"


def PdvScreen(page: ft.Page) -> ft.Control:
    operator_name = _operator_name()
    customer_field = _customer_dropdown()
    payment_field = _payment_dropdown()
    product_list = ft.Column(spacing=10, expand=True, scroll=ft.ScrollMode.AUTO)
    cart_list = ft.Column(spacing=10, expand=True, scroll=ft.ScrollMode.AUTO)
    total_text = ft.Text(
        _format_money(0),
        size=34,
        weight=ft.FontWeight.BOLD,
        color=theme_color("text_primary"),
    )
    status_text = ft.Text(value="", size=13, color=theme_color("text_muted"), visible=False)
    total_card = _total_card(total_text)
    actions_row = ft.Row(spacing=SPACING_SM)

    def set_status(message: str, color: str, kind: str):
        status_text.value = message
        status_text.color = color
        status_text.visible = True
        show_toast(page, message, kind)

    def refresh_products(search_term: str = ""):
        filtered_products = [
            _product_option(product)
            for product in product_state.load_products(search_term)
            if product.active
        ]

        product_list.controls.clear()

        if not filtered_products:
            product_list.controls.append(
                EmptyState(
                    title="Nenhum produto encontrado",
                    message="Tente buscar por outro nome.",
                )
            )
            return

        for product in filtered_products:
            product_list.controls.append(_product_item(product, add_product))

    def refresh_cart():
        cart_list.controls.clear()

        if not cart_state.items:
            cart_list.controls.append(
                EmptyState(
                    title="Carrinho vazio",
                    message="Adicione produtos para iniciar a venda.",
                )
            )
        else:
            for item in cart_state.items:
                cart_list.controls.append(
                    _cart_item(
                        item=item,
                        on_increment=increment_product,
                        on_decrement=decrement_product,
                        on_remove=remove_product,
                    )
                )

        has_items = bool(cart_state.items)
        total_card.visible = has_items
        actions_row.visible = has_items
        total_text.value = _format_money(cart_state.get_total())

    def add_product(product: dict):
        cart_state.add_item(product)
        status_text.visible = False
        refresh_cart()
        page.update()

    def increment_product(product_id: int):
        cart_state.increase_quantity(product_id)
        status_text.visible = False
        refresh_cart()
        page.update()

    def decrement_product(product_id: int):
        cart_state.decrease_quantity(product_id)
        status_text.visible = False
        refresh_cart()
        page.update()

    def remove_product(product_id: int):
        cart_state.remove_item(product_id)
        status_text.visible = False
        refresh_cart()
        page.update()

    def cancel_sale(_):
        cart_state.clear_cart()
        set_status("Venda cancelada.", theme_color("error"), "warning")
        refresh_cart()
        page.update()

    def finish_sale(_):
        if not cash_register_state.is_open():
            set_status("Abra o caixa antes de finalizar vendas.", theme_color("error"), "error")
            page.update()
            return

        if not cart_state.items:
            set_status("Adicione produtos antes de finalizar.", theme_color("error"), "error")
            page.update()
            return

        if not payment_field.value:
            set_status("Selecione a forma de pagamento.", theme_color("error"), "error")
            page.update()
            return

        current_cash_register = cash_register_state.get_current()
        result = sales_state.add_sale(
            customer=_selected_customer_name(customer_field.value),
            customer_id=None if customer_field.value == NO_CUSTOMER else customer_field.value,
            operator=operator_name,
            operator_id=(auth_state.user or {}).get("id"),
            items=cart_state.items,
            payment_method=payment_field.value,
            cash_register_code=current_cash_register.code,
            cash_register_id=current_cash_register.id,
        )

        if not result["success"]:
            set_status(result["error"], theme_color("error"), "error")
            page.update()
            return

        sale = result["sale"]
        cash_register_state.register_sale(sale.total)
        cart_state.clear_cart()
        set_status(f"Venda {sale.code} finalizada com sucesso.", theme_color("text_muted"), "success")
        refresh_cart()
        page.update()

    actions_row.controls = [
        ft.Container(
            expand=True,
            content=PrimaryButton(
                "Finalizar venda",
                on_click=finish_sale,
            ),
        ),
        ft.Button(
            content="Cancelar venda",
            height=44,
            bgcolor=theme_color("error"),
            color=theme_color("on_error"),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
            ),
            on_click=cancel_sale,
        ),
    ]

    def handle_search(event):
        refresh_products(event.control.value or "")
        page.update()

    refresh_products()
    refresh_cart()

    return ft.Column(
        expand=True,
        spacing=24,
        controls=[
            PageHeader(
                title="PDV",
                subtitle="Busque produtos, monte o carrinho e finalize a venda.",
                actions=[
                    ft.Button(
                        content="Ver vendas",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, SALES_ROUTE),
                    ),
                    ft.Button(
                        content="Caixa",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, CASH_REGISTER_ROUTE),
                    ),
                ],
            ),
            ft.Row(
                expand=True,
                spacing=24,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Container(
                        expand=True,
                        content=SectionCard(
                            title="Produtos",
                            subtitle="Adicione itens ao carrinho rapidamente.",
                            content=[
                                ft.Text(
                                    f"Operador: {operator_name}",
                                    size=13,
                                    color=theme_color("text_muted"),
                                ),
                                ft.Row(
                                    spacing=12,
                                    controls=[
                                        ft.Container(expand=True, content=customer_field),
                                        ft.Container(expand=True, content=payment_field),
                                    ],
                                ),
                                SearchField(
                                    hint_text="Buscar produto...",
                                    on_change=handle_search,
                                ),
                                product_list,
                            ],
                        ),
                    ),
                    ft.Container(
                        width=420,
                        content=SectionCard(
                            title="Carrinho",
                            subtitle="Itens desta venda.",
                            content=[
                                ft.Container(
                                    height=360,
                                    content=cart_list,
                                ),
                                total_card,
                                status_text,
                                actions_row,
                            ],
                        ),
                    ),
                ],
            ),
        ],
    )


def _product_item(product: dict, on_add) -> ft.Control:
    return ft.Container(
        padding=SPACING_MD,
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=4,
                    controls=[
                        ft.Text(
                            product["name"],
                            size=15,
                            weight=ft.FontWeight.W_600,
                            color=theme_color("text_primary"),
                        ),
                        ft.Text(
                            _format_money(product["price"]),
                            size=14,
                            color=theme_color("text_secondary"),
                        ),
                    ],
                ),
                ft.Button(
                    content="Adicionar",
                    icon=ft.Icons.ADD,
                    bgcolor=theme_color("primary"),
                    color=theme_color("on_primary"),
                    height=40,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
                    ),
                    on_click=lambda _: on_add(product),
                ),
            ],
        ),
    )


def _customer_dropdown() -> ft.Dropdown:
    customers = customer_state.load_customers()

    return ft.Dropdown(
        label="Cliente",
        value=NO_CUSTOMER,
        options=[
            ft.DropdownOption(key=NO_CUSTOMER, text=NO_CUSTOMER),
            *[
                ft.DropdownOption(key=str(customer.id), text=customer.name)
                for customer in customers
                if customer.active
            ],
        ],
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
    )


def _payment_dropdown() -> ft.Dropdown:
    return ft.Dropdown(
        label="Forma de pagamento",
        value="Dinheiro",
        options=[
            ft.DropdownOption(key=payment_method, text=payment_method)
            for payment_method in PAYMENT_METHODS
        ],
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
    )


def _operator_name() -> str:
    user = auth_state.user or {}
    return user.get("nome") or user.get("name") or "Operador local"


def _selected_customer_name(customer_id: str | None) -> str:
    if not customer_id or customer_id == NO_CUSTOMER:
        return NO_CUSTOMER

    customer = customer_state.get_customer_by_id(customer_id)
    return customer.name if customer else NO_CUSTOMER


def _product_option(product) -> dict:
    return {
        "id": product.id,
        "name": product.name,
        "price": product.sale_price,
    }


def _cart_item(item: dict, on_increment, on_decrement, on_remove) -> ft.Control:
    subtotal = item["price"] * item["quantity"]

    return ft.Container(
        padding=SPACING_MD,
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    expand=True,
                    spacing=4,
                    controls=[
                        ft.Text(
                            item["name"],
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=theme_color("text_primary"),
                        ),
                        ft.Text(
                            f"Qtd. {item['quantity']} x {_format_money(item['price'])}",
                            size=12,
                            color=theme_color("text_muted"),
                        ),
                    ],
                ),
                ft.Text(
                    _format_money(subtotal),
                    size=14,
                    weight=ft.FontWeight.BOLD,
                    color=theme_color("text_secondary"),
                ),
                ft.Row(
                    spacing=4,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        _quantity_button("-", lambda _: on_decrement(item["id"])),
                        ft.Container(
                            width=34,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Text(
                                str(item["quantity"]),
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=theme_color("text_primary"),
                            ),
                        ),
                        _quantity_button("+", lambda _: on_increment(item["id"])),
                    ],
                ),
                ft.Button(
                    content="Remover",
                    height=36,
                    bgcolor=theme_color("error"),
                    color=theme_color("on_error"),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
                    ),
                    on_click=lambda _: on_remove(item["id"]),
                ),
            ],
        ),
    )


def _quantity_button(label: str, on_click) -> ft.Control:
    return ft.Button(
        content=label,
        width=36,
        height=34,
        bgcolor=theme_color("card"),
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
        ),
        on_click=on_click,
    )


def _total_card(total_text: ft.Text) -> ft.Control:
    return ft.Container(
        padding=20,
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("card"),
        border=ft.border.all(1, theme_color("primary")),
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Text("Total da venda", size=13, color=theme_color("text_muted")),
                total_text,
            ],
        ),
    )


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
