from core.routes import (
    CASH_REGISTER_ROUTE,
    CASH_REGISTER_DETAIL_ROUTE,
    CASH_REGISTER_HISTORY_ROUTE,
    USER_DETAIL_ROUTE,
    USER_EDIT_ROUTE,
    USER_FORM_ROUTE,
    USERS_ROUTE,
)
from state.auth_state import auth_state


ADMIN_ROLE = "admin"
MANAGER_ROLE = "gerente"
SELLER_ROLE = "vendedor"
PERMISSIONS_ENABLED = True


def current_user() -> dict:
    return auth_state.user or {}


def current_user_name() -> str:
    user = current_user()
    return user.get("nome") or user.get("name") or "Operador local"


def current_user_role() -> str:
    return current_user().get("role") or current_user().get("perfil") or SELLER_ROLE


def current_permissions() -> set:
    return set(current_user().get("permissions") or [])


def has_permission(permission: str) -> bool:
    permissions = current_permissions()
    return permission in permissions or "*" in permissions


def can_cancel_sale() -> bool:
    if not PERMISSIONS_ENABLED:
        return True

    return current_user_role() in (ADMIN_ROLE, MANAGER_ROLE) or has_permission("cancel_sales")


def can_access_users() -> bool:
    if not PERMISSIONS_ENABLED:
        return True

    return current_user_role() == ADMIN_ROLE or has_permission("manage_users")


def can_manage_cash_register() -> bool:
    if not PERMISSIONS_ENABLED:
        return True

    return current_user_role() in (ADMIN_ROLE, MANAGER_ROLE) or has_permission("manage_cash_register")


def can_access_route(route: str) -> bool:
    if not PERMISSIONS_ENABLED:
        return True

    if route in (CASH_REGISTER_ROUTE, CASH_REGISTER_HISTORY_ROUTE):
        return can_manage_cash_register()

    if route.startswith(f"{CASH_REGISTER_DETAIL_ROUTE}/"):
        return can_manage_cash_register()

    if route == USERS_ROUTE or route in (USER_FORM_ROUTE,):
        return can_access_users()

    if route.startswith((f"{USER_EDIT_ROUTE}/", f"{USER_DETAIL_ROUTE}/")):
        return can_access_users()

    return True


def find_authorizer(email: str, password: str):
    return None
