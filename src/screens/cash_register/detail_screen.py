import flet as ft

from components.buttons.primary_button import primary_button
from components.cards.section_card import section_card
from components.cards.stat_card import stat_card
from components.feedback.empty_state import empty_state
from components.layout.page_container import responsive_info_row
from components.layout.page_header import page_header
from core.routes import CASH_REGISTER_HISTORY_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from state.cash_register_state import CashRegister, cash_register_state


def cash_register_detail_screen(
    page: ft.Page,
    cash_register: CashRegister | None,
) -> ft.Control:
    if cash_register is None:
        return empty_state(
            title="Caixa nao encontrado",
            message="Volte para o historico e selecione um caixa valido.",
            action=primary_button(
                "Voltar para historico",
                on_click=lambda _: navigate(page, CASH_REGISTER_HISTORY_ROUTE),
            ),
        )

    summary = cash_register_state.get_detail_summary(cash_register)
    amount_reported = summary["amount_reported"]

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            page_header(
                title=cash_register.code,
                subtitle="Resumo operacional do caixa.",
                actions=[
                    ft.Button(
                        content="Voltar",
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, CASH_REGISTER_HISTORY_ROUTE),
                    )
                ],
            ),
            ft.ResponsiveRow(
                spacing=16,
                run_spacing=16,
                controls=[
                    ft.Container(
                        col={"xs": 12, "sm": 6, "xl": 3},
                        content=stat_card(
                            "Total vendido",
                            _format_money(summary["total_sold"]),
                            "Vendas concluidas no caixa",
                            ft.Icons.ATTACH_MONEY,
                        ),
                    ),
                    ft.Container(
                        col={"xs": 12, "sm": 6, "xl": 3},
                        content=stat_card(
                            "Valor esperado",
                            _format_money(summary["final_amount"]),
                            "Inicial + vendas",
                            ft.Icons.POINT_OF_SALE,
                        ),
                    ),
                    ft.Container(
                        col={"xs": 12, "sm": 6, "xl": 3},
                        content=stat_card(
                            "Diferenca",
                            _format_money(summary["difference"]),
                            "Valor informado - esperado",
                            ft.Icons.BALANCE,
                        ),
                    ),
                    ft.Container(
                        col={"xs": 12, "sm": 6, "xl": 3},
                        content=stat_card(
                            "Canceladas",
                            str(summary["canceled_count"]),
                            "Vendas canceladas vinculadas",
                            ft.Icons.CANCEL,
                        ),
                    ),
                ],
            ),
            section_card(
                title="Dados do caixa",
                content=[
                    _info_row(page, "Operador", cash_register.operator),
                    _info_row(page, "Abertura", cash_register.opened_at),
                    _info_row(page, "Fechamento", cash_register.closed_at or "-"),
                    _info_row(page, "Status", cash_register.status.capitalize()),
                    _info_row(page, "Valor inicial", _format_money(summary["initial_amount"])),
                    _info_row(page, "Total vendido", _format_money(summary["total_sold"])),
                    _info_row(page, "Quantidade de vendas", str(summary["sales_count"])),
                    _info_row(page, "Quantidade canceladas", str(summary["canceled_count"])),
                    _info_row(page, "Valor esperado", _format_money(summary["final_amount"])),
                    _info_row(
                        page,
                        "Valor informado",
                        _format_money(amount_reported) if amount_reported is not None else "-",
                    ),
                    _info_control_row(
                        page,
                        "Diferenca",
                        ft.Text(
                            _format_money(summary["difference"]),
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=_difference_color(summary["difference"]),
                        ),
                    ),
                    _info_row(page, "Observacoes", cash_register.notes or "-"),
                ],
            ),
            section_card(
                title="Totais por pagamento",
                subtitle="Baseado nas vendas vinculadas a este caixa.",
                content=_payment_rows(summary["payment_totals"]),
            ),
        ],
    )


def _payment_rows(payment_totals: dict) -> list[ft.Control]:
    if not payment_totals:
        return [
            empty_state(
                title="Sem vendas detalhadas",
                message="Nao ha vendas vinculadas a este caixa para totalizar pagamentos.",
            )
        ]

    rows = [_payment_header()]

    for payment_method, total in payment_totals.items():
        rows.append(
            ft.Container(
                padding=ft.padding.symmetric(horizontal=14, vertical=12),
                border_radius=BORDER_RADIUS_MD,
                border=ft.border.all(1, theme_color("border")),
                content=ft.Row(
                    controls=[
                        _cell(payment_method, 2, weight=ft.FontWeight.W_600),
                        _cell(_format_money(total), 1, color=theme_color("text_secondary")),
                    ],
                ),
            )
        )

    return rows


def _payment_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            controls=[
                _cell("Forma de pagamento", 2, muted=True),
                _cell("Total", 1, muted=True),
            ],
        ),
    )


def _info_row(page: ft.Page, label: str, value: str) -> ft.Control:
    return _info_control_row(
        page,
        label,
        ft.Text(value, size=14, weight=ft.FontWeight.W_600, color=theme_color("text_primary")),
    )


def _info_control_row(page: ft.Page, label: str, value_control: ft.Control) -> ft.Control:
    return responsive_info_row(page, label, value_control, label_width=190)


def _cell(
    text: str,
    expand: int,
    color: str | None = None,
    weight=None,
    muted: bool = False,
) -> ft.Control:
    return ft.Container(
        expand=expand,
        content=ft.Text(
            text,
            size=12 if muted else 13,
            weight=ft.FontWeight.W_600 if muted else weight,
            color=theme_color("text_muted") if muted else color or theme_color("text_primary"),
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
    )


def _difference_color(value: float) -> str:
    if value < 0:
        return theme_color("error")

    if value > 0:
        return theme_color("success")

    return theme_color("text_primary")


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
