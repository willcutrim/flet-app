import flet as ft

from components.cards.section_card import SectionCard
from components.cards.stat_card import StatCard
from components.charts.payment_pie_chart import PaymentPieChart
from components.charts.sales_bar_chart import SalesBarChart
from components.charts.sales_line_chart import SalesLineChart
from components.layout.page_header import PageHeader
from components.tables.recent_sales_table import RecentSalesTable
from components.tables.stock_alert_list import StockAlertList
from state.auth_state import auth_state
from state.dashboard_state import dashboard_state


def DashboardScreen() -> ft.Control:
    user = auth_state.user or {}
    user_name = user.get("nome")
    welcome_message = f"Bem-vindo, {user_name}" if user_name else "Bem-vindo"
    dashboard_state.load_dashboard()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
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
                content=StatCard(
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
                content=SectionCard(
                    title="Vendas por dia",
                    subtitle="Receita consolidada por data.",
                    content=SalesBarChart(dashboard_state.sales_by_day),
                ),
            ),
            ft.Container(
                col={"xs": 12, "md": 6},
                content=SectionCard(
                    title="Formas de pagamento",
                    subtitle="Participacao por meio de pagamento.",
                    content=PaymentPieChart(dashboard_state.sales_by_payment_method),
                ),
            ),
            ft.Container(
                col=12,
                content=SectionCard(
                    title="Evolucao de vendas",
                    subtitle="Tendencia dos ultimos dias.",
                    content=SalesLineChart(dashboard_state.sales_trend),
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
                content=SectionCard(
                    title="Ultimas vendas",
                    subtitle="Movimentacoes recentes para acompanhamento rapido.",
                    content=RecentSalesTable(dashboard_state.recent_sales),
                ),
            ),
            ft.Container(
                col={"xs": 12, "lg": 4},
                content=SectionCard(
                    title="Alertas de estoque",
                    subtitle="Produtos abaixo do minimo operacional.",
                    content=StockAlertList(dashboard_state.low_stock_products),
                ),
            ),
        ],
    )
