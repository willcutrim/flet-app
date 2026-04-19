import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.toast_message import show_toast
from components.layout.page_header import PageHeader
from core.routes import CUSTOMERS_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.customer_dto import CustomerDTO
from state.customer_state import customer_state


def CustomerFormScreen(page: ft.Page, customer: CustomerDTO | None = None) -> ft.Control:
    is_editing = customer is not None
    name_field = _text_field("Nome *", value=customer.name if customer else "")
    phone_field = _phone_field("Telefone *", page)
    email_field = _text_field(
        "Email",
        keyboard_type=ft.KeyboardType.EMAIL,
        value=customer.email if customer else "",
    )
    document_field = _document_field("CPF/CNPJ", page)
    birth_date_field = _date_field("Data de nascimento", page)
    notes_field = _text_field(
        "Observacoes",
        multiline=True,
        value=customer.notes if customer else "",
    )

    if customer:
        phone_field.value = customer.phone
        document_field.value = customer.document
        birth_date_field.value = customer.birth_date

    active_switch = ft.Switch(
        label="Cliente ativo",
        value=customer.active if customer else True,
        active_color=theme_color("primary"),
        label_text_style=ft.TextStyle(color=theme_color("text_primary")),
    )
    status_text = ft.Text(value="", size=14, color=theme_color("text_muted"), visible=False)

    def show_status(message: str, color: str):
        status_text.value = message
        status_text.color = color
        status_text.visible = True
        show_toast(page, message, "error" if color == theme_color("error") else "success")
        page.update()

    def handle_save(_):
        if not name_field.value or not name_field.value.strip():
            show_status("Informe o nome do cliente.", theme_color("error"))
            return

        if not phone_field.value or not phone_field.value.strip():
            show_status("Informe o telefone do cliente.", theme_color("error"))
            return

        if email_field.value and not _is_valid_email(email_field.value):
            show_status("Informe um email valido ou deixe o campo vazio.", theme_color("error"))
            return

        customer_data = {
            "name": name_field.value.strip(),
            "phone": phone_field.value.strip(),
            "email": email_field.value.strip(),
            "document": document_field.value.strip(),
            "birth_date": birth_date_field.value.strip(),
            "notes": notes_field.value.strip(),
            "active": bool(active_switch.value),
        }

        result = customer_state.save_customer(
            customer_data,
            customer_id=customer.id if customer else None,
        )

        if not result["success"]:
            show_status(result["error"], theme_color("error"))
            return

        show_status(
            "Cliente atualizado com sucesso." if is_editing else "Cliente criado com sucesso.",
            theme_color("text_muted"),
        )
        navigate(page, CUSTOMERS_ROUTE)

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title="Editar cliente" if is_editing else "Novo cliente",
                subtitle=(
                    "Atualize os dados do cliente."
                    if is_editing
                    else "Cadastre dados de contato e identificacao do cliente."
                ),
            ),
            SectionCard(
                title="Dados do cliente",
                subtitle="Campos marcados com * sao obrigatorios.",
                content=[
                    _field_row(name_field, phone_field),
                    _field_row(email_field, document_field),
                    _field_row(birth_date_field, active_switch),
                    notes_field,
                    status_text,
                    _actions(
                        on_save=handle_save,
                        on_cancel=lambda _: navigate(page, CUSTOMERS_ROUTE),
                    ),
                ],
            ),
        ],
    )


def _text_field(
    label: str,
    multiline: bool = False,
    keyboard_type: ft.KeyboardType = ft.KeyboardType.TEXT,
    on_change=None,
    value: str = "",
) -> ft.TextField:
    return ft.TextField(
        value=value,
        label=label,
        keyboard_type=keyboard_type,
        multiline=multiline,
        min_lines=4 if multiline else None,
        max_lines=4 if multiline else 1,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
        on_change=on_change,
    )


def _phone_field(label: str, page: ft.Page) -> ft.TextField:
    return _text_field(
        label,
        keyboard_type=ft.KeyboardType.PHONE,
        on_change=lambda event: _apply_mask(
            event,
            _format_phone(event.control.value),
            page,
        ),
    )


def _document_field(label: str, page: ft.Page) -> ft.TextField:
    return _text_field(
        label,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=lambda event: _apply_mask(
            event,
            _format_document(event.control.value),
            page,
        ),
    )


def _date_field(label: str, page: ft.Page) -> ft.TextField:
    return _text_field(
        label,
        keyboard_type=ft.KeyboardType.DATETIME,
        on_change=lambda event: _apply_mask(
            event,
            _format_date(event.control.value),
            page,
        ),
    )


def _field_row(left: ft.Control, right: ft.Control) -> ft.Control:
    return ft.Row(
        spacing=16,
        controls=[
            ft.Container(expand=True, content=left),
            ft.Container(expand=True, content=right),
        ],
    )


def _actions(on_save, on_cancel) -> ft.Control:
    return ft.Row(
        spacing=12,
        alignment=ft.MainAxisAlignment.END,
        controls=[
            ft.Button(
                content="Cancelar",
                height=44,
                color=theme_color("text_primary"),
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
                ),
                on_click=on_cancel,
            ),
            PrimaryButton("Salvar cliente", icon=ft.Icons.SAVE, on_click=on_save),
        ],
    )


def _is_valid_email(value: str) -> bool:
    email = value.strip()
    return "@" in email and "." in email.split("@")[-1]


def _apply_mask(event, value: str, page: ft.Page):
    if event.control.value == value:
        return

    event.control.value = value
    page.update()


def _format_phone(value: str | None) -> str:
    digits = _digits_only(value)[:11]

    if len(digits) <= 2:
        return digits

    if len(digits) <= 6:
        return f"({digits[:2]}) {digits[2:]}"

    if len(digits) <= 10:
        return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"

    return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"


def _format_document(value: str | None) -> str:
    digits = _digits_only(value)[:14]

    if len(digits) <= 3:
        return digits

    if len(digits) <= 6:
        return f"{digits[:3]}.{digits[3:]}"

    if len(digits) <= 9:
        return f"{digits[:3]}.{digits[3:6]}.{digits[6:]}"

    if len(digits) <= 11:
        return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"

    if len(digits) <= 12:
        return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:]}"

    return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:]}"


def _format_date(value: str | None) -> str:
    digits = _digits_only(value)[:8]

    if len(digits) <= 2:
        return digits

    if len(digits) <= 4:
        return f"{digits[:2]}/{digits[2:]}"

    return f"{digits[:2]}/{digits[2:4]}/{digits[4:]}"


def _digits_only(value: str | None) -> str:
    return "".join(character for character in (value or "") if character.isdigit())
