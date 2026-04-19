import flet as ft

from components.cards.section_card import SectionCard
from components.cards.stat_card import StatCard
from components.layout.page_header import PageHeader
from core.theme import theme_color
from state.auth_state import auth_state


def DashboardScreen() -> ft.Control:
    user = auth_state.user or {}
    user_name = user.get("nome")
    welcome_message = f"Bem-vindo, {user_name}" if user_name else "Bem-vindo"

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title="Dashboard",
                subtitle=welcome_message,
            ),
            ft.Row(
                spacing=16,
                controls=[
                    StatCard(
                        title="Vendas hoje",
                        value="R$ 0,00",
                        description="Aguardando integracao com a API",
                        icon=ft.Icons.SHOPPING_CART,
                    ),
                    StatCard(
                        title="Produtos",
                        value="0",
                        description="Produtos cadastrados",
                        icon=ft.Icons.SHOPPING_CART,
                    ),
                    StatCard(
                        title="Clientes",
                        value="0",
                        description="Clientes cadastrados",
                        icon=ft.Icons.PEOPLE,
                    ),
                ],
            ),
            SectionCard(
                title="Resumo operacional",
                subtitle="Visao inicial para acompanhar o movimento da loja.",
                content=ft.Text(
                    "Os indicadores reais serao exibidos quando a API estiver conectada.",
                    size=16,
                    color=theme_color("text_secondary"),
                ),
            ),
            ft.Text(
                "Use o menu lateral para acessar produtos, clientes e vendas.",
                size=13,
                color=theme_color("text_muted"),
            ),
        ],
    )
