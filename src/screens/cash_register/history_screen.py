import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.empty_state import EmptyState
from components.layout.page_header import PageHeader
from core.routes import CASH_REGISTER_DETAIL_ROUTE, CASH_REGISTER_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from state.cash_register_state import CashRegister, cash_register_state


def CashRegisterHistoryScreen(page: ft.Page) -> ft.Control:
    operator_field = _text_field("Operador")
    start_date_field = _date_field("Data inicial", page)
    end_date_field = _date_field("Data final", page)
    status_field = _status_field()
    register_rows = ft.Column(spacing=8)

    def refresh_history():
        registers = cash_register_state.get_history(
            operator=operator_field.value or "",
            status=status_field.value or "todos",
            start_date=start_date_field.value or "",
            end_date=end_date_field.value or "",
        )

        register_rows.controls.clear()

        if not registers:
            register_rows.controls.append(
                EmptyState(
                    title="Nenhum caixa encontrado",
                    message="Ajuste os filtros para consultar outro periodo ou operador.",
                )
            )
            return

        register_rows.controls.append(_table_header())

        for cash_register in registers:
            register_rows.controls.append(_cash_register_row(page, cash_register))

    def handle_filter(_=None):
        refresh_history()
        page.update()

    def clear_filters(_):
        operator_field.value = ""
        start_date_field.value = ""
        end_date_field.value = ""
        status_field.value = "todos"
        refresh_history()
        page.update()

    refresh_history()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title="Historico de caixa",
                subtitle="Consulte caixas abertos e fechados por operador, periodo e status.",
                actions=[
                    ft.Button(
                        content="Caixa atual",
                        icon=ft.Icons.POINT_OF_SALE,
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, CASH_REGISTER_ROUTE),
                    )
                ],
            ),
            SectionCard(
                title="Filtros",
                content=[
                    ft.Row(
                        spacing=12,
                        controls=[
                            ft.Container(expand=2, content=operator_field),
                            ft.Container(expand=1, content=start_date_field),
                            ft.Container(expand=1, content=end_date_field),
                            ft.Container(expand=1, content=status_field),
                        ],
                    ),
                    ft.Row(
                        spacing=12,
                        alignment=ft.MainAxisAlignment.END,
                        controls=[
                            ft.Button(
                                content="Limpar",
                                height=40,
                                color=theme_color("text_primary"),
                                on_click=clear_filters,
                            ),
                            PrimaryButton("Filtrar", icon=ft.Icons.FILTER_ALT, on_click=handle_filter),
                        ],
                    ),
                ],
            ),
            SectionCard(
                title="Caixas registrados",
                subtitle="Historico carregado da API. Fallback local temporario se a API estiver indisponivel.",
                content=register_rows,
            ),
        ],
    )


def _table_header() -> ft.Control:
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=theme_color("surface"),
        content=ft.Row(
            spacing=12,
            controls=[
                _cell("Codigo", 1, muted=True),
                _cell("Operador", 2, muted=True),
                _cell("Abertura", 2, muted=True),
                _cell("Fechamento", 2, muted=True),
                _cell("Inicial", 1, muted=True),
                _cell("Vendido", 1, muted=True),
                _cell("Diferenca", 1, muted=True),
                _cell("Status", 1, muted=True),
                _cell("Acoes", 1, muted=True),
            ],
        ),
    )


def _cash_register_row(page: ft.Page, cash_register: CashRegister) -> ft.Control:
    summary = cash_register_state.get_summary(cash_register)

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=12),
        border_radius=BORDER_RADIUS_MD,
        border=ft.border.all(1, theme_color("border")),
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _cell(cash_register.code, 1, weight=ft.FontWeight.W_600),
                _cell(cash_register.operator, 2, color=theme_color("text_secondary")),
                _cell(cash_register.opened_at, 2, color=theme_color("text_secondary")),
                _cell(cash_register.closed_at or "-", 2, color=theme_color("text_secondary")),
                _cell(_format_money(cash_register.initial_amount), 1),
                _cell(_format_money(cash_register.total_sold), 1),
                _cell(_format_money(summary["difference"]), 1, color=_difference_color(summary["difference"])),
                ft.Container(expand=1, content=_status_badge(cash_register.status)),
                ft.Container(
                    expand=1,
                    content=ft.Button(
                        content="Ver",
                        height=34,
                        color=theme_color("text_primary"),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
                        ),
                        on_click=lambda _: navigate(
                            page,
                            f"{CASH_REGISTER_DETAIL_ROUTE}/{cash_register.id}",
                        ),
                    ),
                ),
            ],
        ),
    )


def _text_field(label: str, on_change=None) -> ft.TextField:
    return ft.TextField(
        label=label,
        height=44,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
        on_change=on_change,
    )


def _date_field(label: str, page: ft.Page) -> ft.TextField:
    return _text_field(
        label,
        on_change=lambda event: _apply_mask(
            event,
            _format_date(event.control.value),
            page,
        ),
    )


def _status_field() -> ft.Dropdown:
    return ft.Dropdown(
        label="Status",
        value="todos",
        options=[
            ft.DropdownOption(key="todos", text="Todos"),
            ft.DropdownOption(key="aberto", text="Aberto"),
            ft.DropdownOption(key="fechado", text="Fechado"),
        ],
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
    )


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


def _status_badge(status: str) -> ft.Control:
    color = theme_color("success") if status == "aberto" else theme_color("text_muted")
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=10, vertical=5),
        border_radius=BORDER_RADIUS_MD,
        bgcolor=color,
        content=ft.Text(
            status.capitalize(),
            size=12,
            weight=ft.FontWeight.W_600,
            color=theme_color("text_primary"),
        ),
    )


def _difference_color(value: float) -> str:
    if value < 0:
        return theme_color("error")

    if value > 0:
        return theme_color("success")

    return theme_color("text_primary")


def _apply_mask(event, value: str, page: ft.Page):
    if event.control.value == value:
        return

    event.control.value = value
    page.update()


def _format_date(value: str | None) -> str:
    digits = "".join(character for character in (value or "") if character.isdigit())[:8]

    if len(digits) <= 2:
        return digits

    if len(digits) <= 4:
        return f"{digits[:2]}/{digits[2:]}"

    return f"{digits[:2]}/{digits[2:4]}/{digits[4:]}"


def _format_money(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
