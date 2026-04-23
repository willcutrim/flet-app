import flet as ft

from core.routes import (
    CASH_REGISTER_ROUTE,
    CASH_REGISTER_DETAIL_ROUTE,
    CASH_REGISTER_HISTORY_ROUTE,
    CUSTOMER_DETAIL_ROUTE,
    CUSTOMER_EDIT_ROUTE,
    CUSTOMER_FORM_ROUTE,
    CUSTOMERS_ROUTE,
    DASHBOARD_ROUTE,
    INITIAL_ROUTE,
    LOGIN_ROUTE,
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
from core.theme import apply_page_theme, set_theme_mode


def main(page: ft.Page):
    page.title = "Sistema de Vendas"
    set_theme_mode("dark")
    apply_page_theme(page)
    page.padding = 0

    page.window.width = 1280
    page.window.height = 800
    page.window.min_width = 360
    page.window.min_height = 600

    from services.auth_service import auth_service

    auth_service.restore_session(page=page)

    page.on_route_change = lambda event: _handle_route_change(page, event.route)
    page.app_navigate = lambda route: _navigate(page, route)
    page.app_refresh = lambda: _handle_route_change(page, _current_route(page))
    page.on_resized = lambda _: page.app_refresh()

    initial_route = INITIAL_ROUTE if page.route in ("", "/") else page.route
    _handle_route_change(page, initial_route)


def _navigate(page: ft.Page, route: str):
    page.push_route(route)
    _handle_route_change(page, route)


def _handle_route_change(page: ft.Page, route: str):
    from state.auth_state import auth_state

    requested_route = route if route not in ("", "/") else INITIAL_ROUTE
    if requested_route != LOGIN_ROUTE and not auth_state.is_authenticated():
        requested_route = LOGIN_ROUTE
    elif requested_route == LOGIN_ROUTE and auth_state.is_authenticated():
        requested_route = DASHBOARD_ROUTE

    page.app_current_route = requested_route
    page.clean()
    page.add(_build_content(page, requested_route))
    page.update()


def _current_route(page: ft.Page) -> str:
    current_route = getattr(page, "app_current_route", None)
    if current_route:
        return current_route

    return page.route if page.route not in ("", "/") else INITIAL_ROUTE


def _build_content(page: ft.Page, route: str) -> ft.Control:
    from components.feedback.empty_state import EmptyState
    from components.layout.app_shell import AppShell
    from core.permissions import can_access_route

    if not can_access_route(route):
        return AppShell(
            page=page,
            content=EmptyState(
                title="Acesso nao permitido",
                message="Seu perfil nao tem permissao para acessar esta area.",
            ),
            title="Acesso negado",
        )

    if route == DASHBOARD_ROUTE:
        from screens.dashboard.screen import DashboardScreen

        return AppShell(
            page=page,
            content=DashboardScreen(),
            title="Dashboard",
        )

    if route == CASH_REGISTER_ROUTE:
        from screens.cash_register.screen import CashRegisterScreen

        return AppShell(
            page=page,
            content=CashRegisterScreen(page),
            title="Caixa",
        )

    if route == CASH_REGISTER_HISTORY_ROUTE:
        from screens.cash_register.history_screen import CashRegisterHistoryScreen

        return AppShell(
            page=page,
            content=CashRegisterHistoryScreen(page),
            title="Historico de caixa",
        )

    if route.startswith(f"{CASH_REGISTER_DETAIL_ROUTE}/"):
        from screens.cash_register.detail_screen import CashRegisterDetailScreen
        from state.cash_register_state import cash_register_state

        cash_register = cash_register_state.get_by_id(_route_id(route))
        return AppShell(
            page=page,
            content=CashRegisterDetailScreen(page, cash_register=cash_register),
            title="Detalhe do caixa",
        )

    if route == PRODUCTS_ROUTE:
        from screens.products.list_screen import ProductListScreen

        return AppShell(
            page=page,
            content=ProductListScreen(page),
            title="Produtos",
        )

    if route == PRODUCT_FORM_ROUTE:
        from screens.products.form_screen import ProductFormScreen

        return AppShell(
            page=page,
            content=ProductFormScreen(page),
            title="Novo produto",
        )

    if route.startswith(f"{PRODUCT_EDIT_ROUTE}/"):
        from screens.products.form_screen import ProductFormScreen
        from state.product_state import product_state

        product = product_state.get_product_by_id(_route_id(route))
        return AppShell(
            page=page,
            content=ProductFormScreen(page, product=product),
            title="Editar produto",
        )

    if route.startswith(f"{PRODUCT_DETAIL_ROUTE}/"):
        from screens.products.detail_screen import ProductDetailScreen
        from state.product_state import product_state

        product = product_state.get_product_by_id(_route_id(route))
        return AppShell(
            page=page,
            content=ProductDetailScreen(page, product=product),
            title="Produto",
        )

    if route == CUSTOMERS_ROUTE:
        from screens.customers.list_screen import CustomerListScreen

        return AppShell(
            page=page,
            content=CustomerListScreen(page),
            title="Clientes",
        )

    if route == CUSTOMER_FORM_ROUTE:
        from screens.customers.form_screen import CustomerFormScreen

        return AppShell(
            page=page,
            content=CustomerFormScreen(page),
            title="Novo cliente",
        )

    if route.startswith(f"{CUSTOMER_EDIT_ROUTE}/"):
        from screens.customers.form_screen import CustomerFormScreen
        from state.customer_state import customer_state

        customer = customer_state.get_customer_by_id(_route_id(route))
        return AppShell(
            page=page,
            content=CustomerFormScreen(page, customer=customer),
            title="Editar cliente",
        )

    if route.startswith(f"{CUSTOMER_DETAIL_ROUTE}/"):
        from screens.customers.detail_screen import CustomerDetailScreen
        from state.customer_state import customer_state

        customer = customer_state.get_customer_by_id(_route_id(route))
        return AppShell(
            page=page,
            content=CustomerDetailScreen(page, customer=customer),
            title="Cliente",
        )

    if route == SALES_ROUTE:
        from screens.sales.list_screen import SaleListScreen

        return AppShell(
            page=page,
            content=SaleListScreen(page),
            title="Vendas",
        )

    if route.startswith(f"{SALE_DETAIL_ROUTE}/"):
        from screens.sales.detail_screen import SaleDetailScreen
        from state.sales_state import sales_state

        sale = sales_state.get_sale_by_id(_route_id(route))
        return AppShell(
            page=page,
            content=SaleDetailScreen(page, sale=sale),
            title="Venda",
        )

    if route == SALES_PDV_ROUTE:
        from screens.sales.pdv_screen import PdvScreen

        return AppShell(
            page=page,
            content=PdvScreen(page),
            title="PDV",
        )

    if route == USERS_ROUTE:
        from screens.users.list_screen import UserListScreen

        return AppShell(
            page=page,
            content=UserListScreen(page),
            title="Usuarios",
        )

    if route == USER_FORM_ROUTE:
        from screens.users.form_screen import UserFormScreen

        return AppShell(
            page=page,
            content=UserFormScreen(page),
            title="Novo usuario",
        )

    if route.startswith(f"{USER_EDIT_ROUTE}/"):
        from screens.users.form_screen import UserFormScreen
        from state.user_state import user_state

        user = user_state.get_user(_route_id(route))
        return AppShell(
            page=page,
            content=UserFormScreen(page, user=user),
            title="Editar usuario",
        )

    if route.startswith(f"{USER_DETAIL_ROUTE}/"):
        from screens.users.detail_screen import UserDetailScreen
        from state.user_state import user_state

        user = user_state.get_user(_route_id(route))
        return AppShell(
            page=page,
            content=UserDetailScreen(page, user=user),
            title="Usuario",
        )

    from screens.login.screen import LoginScreen

    return LoginScreen(page)


def _route_id(route: str) -> str:
    return route.rstrip("/").split("/")[-1]


if __name__ == "__main__":
    ft.run(main)
