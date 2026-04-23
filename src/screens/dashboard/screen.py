import flet as ft

from components.cards.section_card import section_card
from components.cards.stat_card import stat_card
from components.charts.payment_pie_chart import payment_pie_chart
from components.charts.sales_bar_chart import sales_bar_chart
from components.charts.sales_line_chart import sales_line_chart
from components.layout.page_header import page_header
from components.tables.recent_sales_table import recent_sales_table
from components.tables.stock_alert_list import stock_alert_list
from state.auth_state import auth_state
from state.dashboard_state import dashboard_state


def dashboard_screen() -> ft.Control:
    user = auth_state.user or {}
    user_name = user.get("nome")
    welcome_message = f"Bem-vindo, {user_name}" if user_name else "Bem-vindo"
    dashboard_state.load_dashboard()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title="Dashboard",
                subtitle=welcome_message,
            ),
            _metrics_grid(),
            _charts_grid(),
            _operational_summary(),
        ],
    )


def _metrics_grid() -> ft.Control:
    icons = {
        "sales_today": ft.Icons.POINT_OF_SALE,
        "products_count": ft.Icons.INVENTORY_2,
        "customers_count": ft.Icons.PEOPLE,
        "average_ticket": ft.Icons.QUERY_STATS,
        "canceled_sales_count": ft.Icons.CANCEL,
    }

    return ft.ResponsiveRow(
        spacing=16,
        run_spacing=16,
        controls=[
            ft.Container(
                col={"xs": 12, "sm": 6, "md": 4, "xl": 2.4},
                content=stat_card(
                    title=metric["title"],
                    value=metric["value"],
                    description=metric["description"],
                    icon=icons.get(metric["key"]),
                ),
            )
            for metric in dashboard_state.metric_cards()
        ],
    )


def _charts_grid() -> ft.Control:
    return ft.ResponsiveRow(
        spacing=16,
        run_spacing=16,
        controls=[
            ft.Container(
                col={"xs": 12, "md": 6},
                content=section_card(
                    title="Vendas por dia",
                    subtitle="Receita consolidada por data.",
                    content=sales_bar_chart(dashboard_state.sales_by_day),
                ),
            ),
            ft.Container(
                col={"xs": 12, "md": 6},
                content=section_card(
                    title="Formas de pagamento",
                    subtitle="Participacao por meio de pagamento.",
                    content=payment_pie_chart(dashboard_state.sales_by_payment_method),
                ),
            ),
            ft.Container(
                col=12,
                content=section_card(
                    title="Evolucao de vendas",
                    subtitle="Tendencia dos ultimos dias.",
                    content=sales_line_chart(dashboard_state.sales_trend),
                ),
            ),
        ],
    )


def _operational_summary() -> ft.Control:
    return ft.ResponsiveRow(
        spacing=16,
        run_spacing=16,
        controls=[
            ft.Container(
                col={"xs": 12, "lg": 8},
                content=section_card(
                    title="Ultimas vendas",
                    subtitle="Movimentacoes recentes para acompanhamento rapido.",
                    content=recent_sales_table(dashboard_state.recent_sales),
                ),
            ),
            ft.Container(
                col={"xs": 12, "lg": 4},
                content=section_card(
                    title="Alertas de estoque",
                    subtitle="Produtos abaixo do minimo operacional.",
                    content=stock_alert_list(dashboard_state.low_stock_products),
                ),
            ),
        ],
    )
