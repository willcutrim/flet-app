import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.toast_message import show_toast
from components.layout.page_header import PageHeader
from core.routes import CASH_REGISTER_HISTORY_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from state.auth_state import auth_state
from state.cash_register_state import cash_register_state


def CashRegisterScreen(page: ft.Page) -> ft.Control:
    content = ft.Column(spacing=24)
    status_text = ft.Text(value="", size=14, color=theme_color("text_muted"), visible=False)

    def render():
        content.controls.clear()
        content.controls.append(
            PageHeader(
                title="Caixa",
                subtitle="Controle a abertura e o fechamento do caixa da operacao.",
                actions=[
                    ft.Button(
                        content="Historico",
                        icon=ft.Icons.RECEIPT_LONG,
                        color=theme_color("text_primary"),
                        on_click=lambda _: navigate(page, CASH_REGISTER_HISTORY_ROUTE),
                    )
                ],
            )
        )

        if cash_register_state.is_open():
            content.controls.append(_open_cash_register_view(page, close_cash_register))
        else:
            content.controls.append(_closed_cash_register_view(page, open_cash_register))

        content.controls.append(status_text)

    def show_status(message: str, color: str):
        status_text.value = message
        status_text.color = color
        status_text.visible = True
        show_toast(page, message, "error" if color == theme_color("error") else "success")
        page.update()

    def open_cash_register(initial_amount_field: ft.TextField):
        initial_amount = _parse_money(initial_amount_field.value or "")

        if initial_amount is None:
            show_status("Informe um valor inicial valido.", theme_color("error"))
            return

        result = cash_register_state.open_cash_register(
            operator=_operator_name(),
            initial_amount=initial_amount,
        )
        if not result["success"]:
            show_status(result["error"], theme_color("error"))
            return

        cash_register = result["cash_register"]
        show_status(f"Caixa {cash_register.code} aberto com sucesso.", theme_color("text_muted"))
        render()
        page.update()

    def close_cash_register(amount_reported_field: ft.TextField, notes_field: ft.TextField):
        amount_reported = None

        if amount_reported_field.value and amount_reported_field.value.strip():
            amount_reported = _parse_money(amount_reported_field.value)

            if amount_reported is None:
                show_status("Informe um valor de fechamento valido.", theme_color("error"))
                return

        result = cash_register_state.close_current_cash_register(
            amount_reported=amount_reported,
            notes=notes_field.value or "",
        )
        if not result["success"]:
            show_status(result["error"], theme_color("error"))
            return

        cash_register = result["cash_register"]
        summary = cash_register_state.get_summary(cash_register)
        show_status(
            (
                f"Caixa {cash_register.code} fechado. "
                f"Total final estimado: {_format_money(summary['final_amount'])}."
            ),
            theme_color("text_muted"),
        )
        render()
        page.update()

    render()

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[content],
    )


def _closed_cash_register_view(page: ft.Page, on_open) -> ft.Control:
    initial_amount_field = _money_field("Valor inicial", page)
    last_cash_register = cash_register_state.history[-1] if cash_register_state.history else None

    controls = [
        ft.Text(
            "Nao ha caixa aberto no momento.",
            size=16,
            color=theme_color("text_secondary"),
        ),
        initial_amount_field,
        PrimaryButton(
            "Abrir caixa",
            icon=ft.Icons.POINT_OF_SALE,
            on_click=lambda _: on_open(initial_amount_field),
        ),
    ]

    if last_cash_register and last_cash_register.status == "fechado":
        summary = cash_register_state.get_summary(last_cash_register)
        controls.append(
            ft.Container(
                padding=16,
                border_radius=BORDER_RADIUS_MD,
                border=ft.border.all(1, theme_color("border")),
                content=ft.Column(
                    spacing=8,
                    controls=[
                        ft.Text(
                            f"Ultimo caixa fechado: {last_cash_register.code}",
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=theme_color("text_primary"),
                        ),
                        ft.Text(
                            f"Total vendido: {_format_money(summary['total_sold'])}",
                            size=13,
                            color=theme_color("text_muted"),
                        ),
                        ft.Text(
                            f"Total final estimado: {_format_money(summary['final_amount'])}",
                            size=13,
                            color=theme_color("text_muted"),
                        ),
                    ],
                ),
            )
        )

    return SectionCard(
        title="Abrir caixa",
        subtitle="Informe o valor inicial para iniciar as vendas.",
        content=controls,
    )


def _open_cash_register_view(page: ft.Page, on_close) -> ft.Control:
    cash_register = cash_register_state.get_current()
    summary = cash_register_state.get_summary()
    amount_reported_field = _money_field("Valor informado no fechamento", page)
    notes_field = ft.TextField(
        label="Observacoes",
        multiline=True,
        min_lines=2,
        max_lines=3,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
    )

    return SectionCard(
        title=f"Caixa {cash_register.code}",
        subtitle="Caixa aberto e pronto para registrar vendas.",
        content=[
            _info_row("Operador", cash_register.operator),
            _info_row("Abertura", cash_register.opened_at),
            _info_row("Valor inicial", _format_money(summary["initial_amount"])),
            _info_row("Total vendido", _format_money(summary["total_sold"])),
            _info_row("Quantidade de vendas", str(summary["sales_count"])),
            _info_row("Total final estimado", _format_money(summary["final_amount"])),
            _info_row("Status", cash_register.status.capitalize()),
            amount_reported_field,
            notes_field,
            ft.Row(
                alignment=ft.MainAxisAlignment.END,
                controls=[
                    ft.Button(
                        content="Fechar caixa",
                        height=44,
                        bgcolor=theme_color("error"),
                        color=theme_color("on_error"),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
                        ),
                        on_click=lambda _: on_close(amount_reported_field, notes_field),
                    )
                ],
            ),
        ],
    )


def _info_row(label: str, value: str) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Container(
                width=180,
                content=ft.Text(label, size=13, color=theme_color("text_muted")),
            ),
            ft.Text(
                value,
                size=14,
                weight=ft.FontWeight.W_600,
                color=theme_color("text_primary"),
            ),
        ],
    )


def _money_field(label: str, page: ft.Page) -> ft.TextField:
    return ft.TextField(
        label=label,
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
        on_change=lambda event: _apply_mask(
            event,
            _format_money_input(event.control.value),
            page,
        ),
    )


def _apply_mask(event, value: str, page: ft.Page):
    if event.control.value == value:
        return

    event.control.value = value
    page.update()


def _operator_name() -> str:
    user = auth_state.user or {}
    return user.get("nome") or user.get("name") or "Operador local"


def _parse_money(value: str) -> float | None:
    try:
        normalized = value.strip().replace(".", "").replace(",", ".")
        return float(normalized)
    except ValueError:
        return None


def _format_money_input(value: str | None) -> str:
    digits = "".join(character for character in (value or "") if character.isdigit())

    if not digits:
        return ""

    amount = int(digits) / 100
    return _format_money_value(amount)


def _format_money(value: float) -> str:
    return f"R$ {_format_money_value(value)}"


def _format_money_value(value: float) -> str:
    return f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
