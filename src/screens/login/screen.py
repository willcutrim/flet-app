import flet as ft

from components.feedback.toast_message import show_toast
from core.routes import DASHBOARD_ROUTE, navigate
from core.theme import is_mobile_layout, viewport_width
from services.auth_service import auth_service
from state.auth_state import auth_state


def login_screen(page: ft.Page) -> ft.Control:
    error_text = ft.Text(
        value="",
        color="#F87171",
        size=14,
        visible=False,
    )
    email_field = ft.TextField(
        label="Email",
        border_color="#374151",
        focused_border_color="#2563EB",
        color="#F9FAFB",
        label_style=ft.TextStyle(color="#D1D5DB"),
    )
    password_field = ft.TextField(
        label="Senha",
        password=True,
        can_reveal_password=True,
        border_color="#374151",
        focused_border_color="#2563EB",
        color="#F9FAFB",
        label_style=ft.TextStyle(color="#D1D5DB"),
    )

    def handle_login(_):
        result = auth_service.login(
            email=email_field.value or "",
            password=password_field.value or "",
            page=page,
        )

        if result["success"] and auth_state.is_authenticated():
            if result.get("warning"):
                show_toast(page, result["warning"], "warning")
            navigate(page, DASHBOARD_ROUTE)
            return

        error_text.value = result["error"]
        error_text.visible = True
        show_toast(page, result["error"], "error")
        page.update()

    compact = is_mobile_layout(page)
    form_width = 400 if viewport_width(page) >= 480 else None

    return ft.Container(
        expand=True,
        bgcolor="#0F172A",
        alignment=ft.Alignment.CENTER,
        padding=16 if compact else 24,
        content=ft.Container(
            width=form_width,
            padding=24 if compact else 32,
            border_radius=8,
            bgcolor="#111827",
            content=ft.Column(
                tight=True,
                spacing=20,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text(
                        "Entrar",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color="#F9FAFB",
                        text_align=ft.TextAlign.CENTER,
                    ),
                    email_field,
                    password_field,
                    error_text,
                    ft.Button(
                        content="Entrar",
                        height=48,
                        bgcolor="#2563EB",
                        color="#FFFFFF",
                        on_click=handle_login,
                    ),
                ],
            ),
        ),
    )
