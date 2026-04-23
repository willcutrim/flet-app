import flet as ft

from core.routes import (
    CASH_REGISTER_ROUTE,
    CASH_REGISTER_HISTORY_ROUTE,
    CASH_REGISTER_DETAIL_ROUTE,
    CUSTOMER_DETAIL_ROUTE,
    CUSTOMER_EDIT_ROUTE,
    CUSTOMER_FORM_ROUTE,
    CUSTOMERS_ROUTE,
    DASHBOARD_ROUTE,
    PRODUCT_DETAIL_ROUTE,
    PRODUCT_EDIT_ROUTE,
    PRODUCT_FORM_ROUTE,
    PRODUCTS_ROUTE,
    SALE_DETAIL_ROUTE,
    SALES_PDV_ROUTE,
    SALES_ROUTE,
    USER_DETAIL_ROUTE,
    USER_EDIT_ROUTE,
    USER_FORM_ROUTE,
    USERS_ROUTE,
)
from core.routes import navigate
from core.permissions import can_access_users, can_manage_cash_register
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
    SIDEBAR_WIDTH,
    SPACING_MD,
    SPACING_LG,
    is_dark_theme,
    is_mobile_layout,
    is_sidebar_collapsed,
    page_horizontal_padding,
    toggle_page_theme,
)


def app_shell(page: ft.Page, content: ft.Control, title: str = "") -> ft.Control:
    compact_sidebar = is_sidebar_collapsed(page)

    return ft.Container(
        expand=True,
        bgcolor=theme_color("background"),
        content=ft.Row(
            spacing=0,
            controls=[
                _sidebar(page, compact=compact_sidebar),
                ft.Container(
                    expand=True,
                    content=ft.Column(
                        spacing=0,
                        controls=[
                            _header(page, title, compact=compact_sidebar),
                            ft.Container(
                                expand=True,
                                padding=page_horizontal_padding(page),
                                content=content,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )


def _sidebar(page: ft.Page, compact: bool = False) -> ft.Control:
    sidebar_width = 76 if compact else SIDEBAR_WIDTH
    padding = SPACING_MD if compact else SPACING_LG

    return ft.Container(
        width=sidebar_width,
        bgcolor=theme_color("sidebar"),
        padding=padding,
        border=ft.border.only(right=ft.BorderSide(1, theme_color("border"))),
        content=ft.Column(
            spacing=SPACING_LG,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER if compact else ft.MainAxisAlignment.START,
                    spacing=12 if not compact else 0,
                    controls=[
                        ft.Icon(
                            ft.Icons.POINT_OF_SALE,
                            size=22,
                            color=theme_color("text_primary"),
                        ),
                        *(
                            [
                                ft.Column(
                                    spacing=4,
                                    controls=[
                                        ft.Text(
                                            "Sistema de Vendas",
                                            size=18,
                                            weight=ft.FontWeight.BOLD,
                                            color=theme_color("text_primary"),
                                        ),
                                        ft.Text(
                                            "PDV e gestao comercial",
                                            size=12,
                                            color=theme_color("text_muted"),
                                        ),
                                    ],
                                )
                            ]
                            if not compact
                            else []
                        ),
                    ],
                ),
                ft.Column(
                    spacing=8,
                    controls=[
                        _menu_item(
                            page=page,
                            icon=ft.Icons.DASHBOARD,
                            label="Dashboard",
                            route=DASHBOARD_ROUTE,
                            compact=compact,
                        ),
                        *(
                            [
                                _menu_item(
                                    page=page,
                                    icon=ft.Icons.POINT_OF_SALE,
                                    label="Caixa",
                                    route=CASH_REGISTER_ROUTE,
                                    compact=compact,
                                ),
                                _menu_item(
                                    page=page,
                                    icon=ft.Icons.RECEIPT_LONG,
                                    label="Historico caixa",
                                    route=CASH_REGISTER_HISTORY_ROUTE,
                                    compact=compact,
                                ),
                            ]
                            if can_manage_cash_register()
                            else []
                        ),
                        _menu_item(
                            page=page,
                            icon=ft.Icons.SHOPPING_CART,
                            label="Produtos",
                            route=PRODUCTS_ROUTE,
                            compact=compact,
                        ),
                        _menu_item(
                            page=page,
                            icon=ft.Icons.PEOPLE,
                            label="Clientes",
                            route=CUSTOMERS_ROUTE,
                            compact=compact,
                        ),
                        _menu_item(
                            page=page,
                            icon=ft.Icons.SHOPPING_CART,
                            label="Vendas",
                            route=SALES_ROUTE,
                            compact=compact,
                        ),
                        *(
                            [
                                _menu_item(
                                    page=page,
                                    icon=ft.Icons.PEOPLE,
                                    label="Usuarios",
                                    route=USERS_ROUTE,
                                    compact=compact,
                                )
                            ]
                            if can_access_users()
                            else []
                        ),
                    ],
                ),
            ],
        ),
    )


def _header(page: ft.Page, title: str, compact: bool = False) -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(
            horizontal=page_horizontal_padding(page),
            vertical=SPACING_MD if is_mobile_layout(page) else 14,
        ),
        bgcolor=theme_color("background"),
        border=ft.border.only(bottom=ft.BorderSide(1, theme_color("border"))),
        alignment=ft.Alignment.CENTER_LEFT,
        content=ft.ResponsiveRow(
            spacing=12,
            run_spacing=10,
            controls=[
                ft.Container(
                    col={"xs": 12, "md": 7},
                    content=ft.Text(
                        title or "Sistema de Vendas",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=theme_color("text_primary"),
                    ),
                ),
                ft.Container(
                    col={"xs": 12, "md": 5},
                    content=ft.Row(
                        wrap=True,
                        spacing=8,
                        run_spacing=8,
                        alignment=ft.MainAxisAlignment.END,
                        controls=[
                            _theme_toggle_button(page, compact=compact),
                            _logout_button(page, compact=compact),
                        ],
                    ),
                ),
            ],
        ),
    )


def _logout_button(page: ft.Page, compact: bool = False) -> ft.Control:
    from core.routes import LOGIN_ROUTE
    from services.auth_service import auth_service

    def handle_logout(_):
        auth_service.logout(page=page)
        navigate(page, LOGIN_ROUTE)

    return ft.Button(
        content="Sair",
        icon=ft.Icons.LOGOUT,
        height=38,
        bgcolor=theme_color("card"),
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
            side=ft.BorderSide(1, theme_color("border")),
        ),
        on_click=handle_logout,
    )


def _theme_toggle_button(page: ft.Page, compact: bool = False) -> ft.Control:
    is_dark = is_dark_theme()

    def handle_toggle(_):
        toggle_page_theme(page)
        refresh = getattr(page, "app_refresh", None)
        if refresh:
            refresh()
        else:
            page.update()

    return ft.Button(
        content="Tema" if compact else ("Light" if is_dark else "Dark"),
        icon=ft.Icons.LIGHT_MODE if is_dark else ft.Icons.DARK_MODE,
        height=38,
        bgcolor=theme_color("card"),
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
            side=ft.BorderSide(1, theme_color("border")),
        ),
        on_click=handle_toggle,
    )


def _menu_item(
    page: ft.Page,
    icon: str,
    label: str,
    route: str,
    compact: bool = False,
) -> ft.Control:
    current_route = getattr(page, "app_current_route", page.route)
    is_selected = _is_route_selected(current_route, route)

    return ft.Container(
        height=46,
        padding=ft.padding.symmetric(horizontal=SPACING_MD),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("primary") if is_selected else None,
        ink=True,
        tooltip=label if compact else None,
        on_click=lambda _: navigate(page, route),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER if compact else ft.MainAxisAlignment.START,
            spacing=12 if not compact else 0,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(
                    icon,
                    size=20,
                    color=theme_color("on_primary")
                    if is_selected
                    else theme_color("text_secondary"),
                ),
                *(
                    [
                        ft.Text(
                            label,
                            size=14,
                            weight=ft.FontWeight.W_500,
                            color=theme_color("on_primary")
                            if is_selected
                            else theme_color("text_secondary"),
                        )
                    ]
                    if not compact
                    else []
                ),
            ],
        ),
    )


def _is_route_selected(current_route: str, menu_route: str) -> bool:
    if current_route == menu_route:
        return True

    if menu_route == PRODUCTS_ROUTE:
        return current_route in (PRODUCT_FORM_ROUTE,) or current_route.startswith(
            (f"{PRODUCT_EDIT_ROUTE}/", f"{PRODUCT_DETAIL_ROUTE}/")
        )

    if menu_route == CUSTOMERS_ROUTE:
        return current_route in (CUSTOMER_FORM_ROUTE,) or current_route.startswith(
            (f"{CUSTOMER_EDIT_ROUTE}/", f"{CUSTOMER_DETAIL_ROUTE}/")
        )

    if menu_route == SALES_ROUTE:
        return current_route == SALES_PDV_ROUTE or current_route.startswith(
            f"{SALE_DETAIL_ROUTE}/"
        )

    if menu_route == USERS_ROUTE:
        return current_route in (USER_FORM_ROUTE,) or current_route.startswith(
            (f"{USER_EDIT_ROUTE}/", f"{USER_DETAIL_ROUTE}/")
        )

    if menu_route == CASH_REGISTER_HISTORY_ROUTE:
        return current_route.startswith(f"{CASH_REGISTER_DETAIL_ROUTE}/")

    return False
