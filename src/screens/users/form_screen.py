import flet as ft

from components.buttons.primary_button import PrimaryButton
from components.cards.section_card import SectionCard
from components.feedback.toast_message import show_toast
from components.layout.page_header import PageHeader
from core.routes import USERS_ROUTE, navigate
from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)
from models.dto.user_dto import UserDTO
from services.user_service import USER_ROLES
from state.user_state import user_state


def UserFormScreen(page: ft.Page, user: UserDTO | None = None) -> ft.Control:
    is_editing = user is not None
    name_field = _text_field("Nome *", value=user.name if user else "")
    email_field = _text_field(
        "Email *",
        keyboard_type=ft.KeyboardType.EMAIL,
        value=user.email if user else "",
    )
    phone_field = _phone_field("Telefone", page)
    role_field = _role_field(_normalize_role(user.role) if user else USER_ROLES[-1])
    password_field = _text_field("Senha inicial" if not user else "Nova senha")
    password_field.password = True
    password_field.can_reveal_password = True
    active_switch = ft.Switch(
        label="Usuario ativo",
        value=user.active if user else True,
        active_color=theme_color("primary"),
        label_text_style=ft.TextStyle(color=theme_color("text_primary")),
    )
    status_text = ft.Text(value="", size=14, color=theme_color("text_muted"), visible=False)

    if user:
        phone_field.value = user.phone

    def show_status(message: str, color: str):
        status_text.value = message
        status_text.color = color
        status_text.visible = True
        show_toast(page, message, "error" if color == theme_color("error") else "success")
        page.update()

    def handle_save(_):
        if not name_field.value or not name_field.value.strip():
            show_status("Informe o nome do usuario.", theme_color("error"))
            return

        if not email_field.value or not email_field.value.strip():
            show_status("Informe o email do usuario.", theme_color("error"))
            return

        if not _is_valid_email(email_field.value):
            show_status("Informe um email valido.", theme_color("error"))
            return

        if not user and not (password_field.value or "").strip():
            show_status("Informe a senha inicial do usuario.", theme_color("error"))
            return

        result = user_state.save_user(
            {
                "name": name_field.value.strip(),
                "email": email_field.value.strip(),
                "phone": phone_field.value.strip(),
                "role": role_field.value,
                "active": bool(active_switch.value),
                "password": (password_field.value or "").strip(),
            },
            user_id=user.id if user else None,
        )

        if not result["success"]:
            show_status(result["error"], theme_color("error"))
            return

        show_status(
            "Usuario atualizado com sucesso." if is_editing else "Usuario criado com sucesso.",
            theme_color("text_muted"),
        )
        navigate(page, USERS_ROUTE)

    return ft.Column(
        spacing=24,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            PageHeader(
                title="Editar usuario" if is_editing else "Novo usuario",
                subtitle="Defina os dados e o perfil de acesso do usuario.",
            ),
            SectionCard(
                title="Dados do usuario",
                subtitle="Campos marcados com * sao obrigatorios.",
                content=[
                    _field_row(name_field, email_field),
                    _field_row(phone_field, role_field),
                    password_field,
                    active_switch,
                    status_text,
                    _actions(
                        on_save=handle_save,
                        on_cancel=lambda _: navigate(page, USERS_ROUTE),
                    ),
                ],
            ),
        ],
    )


def _text_field(label: str, keyboard_type: ft.KeyboardType = ft.KeyboardType.TEXT, value: str = "", on_change=None) -> ft.TextField:
    return ft.TextField(
        value=value,
        label=label,
        keyboard_type=keyboard_type,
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
        on_change=lambda event: _apply_mask(event, _format_phone(event.control.value), page),
    )


def _role_field(value: str) -> ft.Dropdown:
    return ft.Dropdown(
        label="Perfil",
        value=value,
        options=[ft.DropdownOption(key=role, text=role) for role in USER_ROLES],
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        label_style=ft.TextStyle(color=theme_color("text_muted")),
    )


def _normalize_role(value: str) -> str:
    return "vendedor" if value == "vendedor/caixa" else value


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
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD)),
                on_click=on_cancel,
            ),
            PrimaryButton("Salvar usuario", icon=ft.Icons.SAVE, on_click=on_save),
        ],
    )


def _apply_mask(event, value: str, page: ft.Page):
    if event.control.value == value:
        return

    event.control.value = value
    page.update()


def _format_phone(value: str | None) -> str:
    digits = "".join(character for character in (value or "") if character.isdigit())[:11]

    if len(digits) <= 2:
        return digits

    if len(digits) <= 6:
        return f"({digits[:2]}) {digits[2:]}"

    if len(digits) <= 10:
        return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"

    return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"


def _is_valid_email(value: str) -> bool:
    email = value.strip()
    return "@" in email and "." in email.split("@")[-1]
