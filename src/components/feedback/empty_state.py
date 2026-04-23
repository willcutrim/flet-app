import flet as ft

from core.theme import theme_color


def empty_state(
    title: str,
    message: str | None = None,
    action: ft.Control | None = None,
) -> ft.Control:
    controls = [
        ft.Icon(ft.Icons.INBOX, size=42, color=theme_color("text_muted")),
        ft.Text(
            title,
            size=18,
            weight=ft.FontWeight.BOLD,
            color=theme_color("text_primary"),
            text_align=ft.TextAlign.CENTER,
        ),
    ]

    if message:
        controls.append(
            ft.Text(
                message,
                size=14,
                color=theme_color("text_muted"),
                text_align=ft.TextAlign.CENTER,
            )
        )

    if action:
        controls.append(action)

    return ft.Container(
        padding=32,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            tight=True,
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=controls,
        ),
    )
