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
    HEADER_HEIGHT,
    SIDEBAR_WIDTH,
    SPACING_MD,
    SPACING_LG,
    is_dark_theme,
    toggle_page_theme,
)


def AppShell(page: ft.Page, content: ft.Control, title: str = "") -> ft.Control:
    return ft.Container(
        expand=True,
        bgcolor=theme_color("background"),
        content=ft.Row(
            spacing=0,
            controls=[
                _sidebar(page),
                ft.Container(
                    expand=True,
                    content=ft.Column(
                        spacing=0,
                        controls=[
                            _header(page, title),
                            ft.Container(
                                expand=True,
                                padding=SPACING_LG,
                                content=content,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )


def _sidebar(page: ft.Page) -> ft.Control:
    return ft.Container(
        width=SIDEBAR_WIDTH,
        bgcolor=theme_color("sidebar"),
        padding=SPACING_LG,
        border=ft.border.only(right=ft.BorderSide(1, theme_color("border"))),
        content=ft.Column(
            spacing=SPACING_LG,
            controls=[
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
                ),
                ft.Column(
                    spacing=8,
                    controls=[
                        _menu_item(
                            page=page,
                            icon=ft.Icons.DASHBOARD,
                            label="Dashboard",
                            route=DASHBOARD_ROUTE,
                        ),
                        *(
                            [
                                _menu_item(
                                    page=page,
                                    icon=ft.Icons.POINT_OF_SALE,
                                    label="Caixa",
                                    route=CASH_REGISTER_ROUTE,
                                ),
                                _menu_item(
                                    page=page,
                                    icon=ft.Icons.RECEIPT_LONG,
                                    label="Historico caixa",
                                    route=CASH_REGISTER_HISTORY_ROUTE,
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
                        ),
                        _menu_item(
                            page=page,
                            icon=ft.Icons.PEOPLE,
                            label="Clientes",
                            route=CUSTOMERS_ROUTE,
                        ),
                        _menu_item(
                            page=page,
                            icon=ft.Icons.SHOPPING_CART,
                            label="Vendas",
                            route=SALES_ROUTE,
                        ),
                        *(
                            [
                                _menu_item(
                                    page=page,
                                    icon=ft.Icons.PEOPLE,
                                    label="Usuarios",
                                    route=USERS_ROUTE,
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


def _header(page: ft.Page, title: str) -> ft.Control:
    return ft.Container(
        height=HEADER_HEIGHT,
        padding=ft.padding.symmetric(horizontal=SPACING_LG),
        bgcolor=theme_color("background"),
        border=ft.border.only(bottom=ft.BorderSide(1, theme_color("border"))),
        alignment=ft.Alignment.CENTER_LEFT,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    title or "Sistema de Vendas",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=theme_color("text_primary"),
                ),
                ft.Row(
                    spacing=8,
                    controls=[
                        _theme_toggle_button(page),
                        _logout_button(page),
                    ],
                ),
            ],
        ),
    )


def _logout_button(page: ft.Page) -> ft.Control:
    from core.routes import LOGIN_ROUTE
    from services.auth_service import auth_service

    def handle_logout(_):
        auth_service.logout(page=page)
        navigate(page, LOGIN_ROUTE)

    return ft.Button(
        content="Sair",
        icon=ft.Icons.LOGOUT,
        height=38,
        width=96,
        bgcolor=theme_color("card"),
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
            side=ft.BorderSide(1, theme_color("border")),
        ),
        on_click=handle_logout,
    )


def _theme_toggle_button(page: ft.Page) -> ft.Control:
    is_dark = is_dark_theme()

    def handle_toggle(_):
        toggle_page_theme(page)
        refresh = getattr(page, "app_refresh", None)
        if refresh:
            refresh()
        else:
            page.update()

    return ft.Button(
        content="Light" if is_dark else "Dark",
        icon=ft.Icons.LIGHT_MODE if is_dark else ft.Icons.DARK_MODE,
        height=38,
        width=112,
        bgcolor=theme_color("card"),
        color=theme_color("text_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
            side=ft.BorderSide(1, theme_color("border")),
        ),
        on_click=handle_toggle,
    )


def _menu_item(page: ft.Page, icon: str, label: str, route: str) -> ft.Control:
    current_route = getattr(page, "app_current_route", page.route)
    is_selected = _is_route_selected(current_route, route)

    return ft.Container(
        height=46,
        padding=ft.padding.symmetric(horizontal=SPACING_MD),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("primary") if is_selected else None,
        ink=True,
        on_click=lambda _: navigate(page, route),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(
                    icon,
                    size=20,
                    color=theme_color("on_primary")
                    if is_selected
                    else theme_color("text_secondary"),
                ),
                ft.Text(
                    label,
                    size=14,
                    weight=ft.FontWeight.W_500,
                    color=theme_color("on_primary")
                    if is_selected
                    else theme_color("text_secondary"),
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
