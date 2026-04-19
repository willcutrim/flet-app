LOGIN_ROUTE = "/login"
DASHBOARD_ROUTE = "/dashboard"
CASH_REGISTER_ROUTE = "/cash-register"
CASH_REGISTER_HISTORY_ROUTE = "/cash-register/history"
CASH_REGISTER_DETAIL_ROUTE = "/cash-register/detail"
PRODUCTS_ROUTE = "/products"
PRODUCT_FORM_ROUTE = "/products/form"
PRODUCT_EDIT_ROUTE = "/products/edit"
PRODUCT_DETAIL_ROUTE = "/products/detail"
CUSTOMERS_ROUTE = "/customers"
CUSTOMER_FORM_ROUTE = "/customers/form"
CUSTOMER_EDIT_ROUTE = "/customers/edit"
CUSTOMER_DETAIL_ROUTE = "/customers/detail"
SALES_ROUTE = "/sales"
SALES_PDV_ROUTE = "/sales/pdv"
SALE_DETAIL_ROUTE = "/sales/detail"
USERS_ROUTE = "/users"
USER_FORM_ROUTE = "/users/form"
USER_EDIT_ROUTE = "/users/edit"
USER_DETAIL_ROUTE = "/users/detail"
INITIAL_ROUTE = LOGIN_ROUTE


def navigate(page, route: str):
    app_navigate = getattr(page, "app_navigate", None)

    if app_navigate:
        app_navigate(route)
        return

    page.push_route(route)
