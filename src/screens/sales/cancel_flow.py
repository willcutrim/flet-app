import flet as ft

from components.feedback.toast_message import show_toast
from core.permissions import can_cancel_sale, current_user_name
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
    viewport_width,
)
from models.dto.sale_dto import SaleDTO
from state.sales_state import sales_state


def open_cancel_sale_dialog(page: ft.Page, sale: SaleDTO, on_success=None):
    if not can_cancel_sale():
        show_toast(page, "Seu perfil nao tem permissao para cancelar vendas.", "error")
        page.update()
        return

    reason_field = _text_field("Motivo do cancelamento", multiline=True)
    error_text = ft.Text(value="", size=13, color=theme_color("error"), visible=False)

    def close_dialog(_=None):
        page.pop_dialog()
        page.update()

    def confirm_cancel(_):
        reason = (reason_field.value or "").strip()

        if not reason:
            error_text.value = "Informe o motivo do cancelamento."
            error_text.visible = True
            page.update()
            return

        canceled_by = current_user_name()
        authorized_by = canceled_by

        canceled = sales_state.cancel_sale(
            sale_id=sale.id,
            reason=reason,
            canceled_by=canceled_by,
            authorized_by=authorized_by,
        )

        if not canceled:
            error_text.value = sales_state.last_error or "Esta venda ja esta cancelada."
            error_text.visible = True
            page.update()
            return

        page.pop_dialog()

        if on_success:
            on_success()

        show_toast(page, f"Venda {sale.code} cancelada.", "warning")

        page.update()

    dialog = ft.AlertDialog(
        modal=True,
        title="Cancelar venda",
        content=ft.Column(
            tight=True,
            width=420 if viewport_width(page) >= 520 else None,
            spacing=12,
            controls=[reason_field, error_text],
        ),
        actions=[
            ft.TextButton(content="Voltar", on_click=close_dialog),
            ft.Button(
                content="Confirmar cancelamento",
                bgcolor=theme_color("error"),
                color=theme_color("on_error"),
                on_click=confirm_cancel,
            ),
        ],
    )
    page.show_dialog(dialog)
    page.update()


def _text_field(label: str, multiline: bool = False) -> ft.TextField:
    return ft.TextField(
        label=label,
        multiline=multiline,
        min_lines=3 if multiline else None,
        max_lines=3 if multiline else 1,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
    )
