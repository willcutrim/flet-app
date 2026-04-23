import flet as ft

from core.theme import BORDER_RADIUS_MD, theme_color


def primary_button(
    text: str,
    on_click=None,
    icon: str | None = None,
) -> ft.Control:
    return ft.Button(
        content=text,
        icon=icon,
        height=44,
        bgcolor=theme_color("primary"),
        color=theme_color("on_primary"),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
        ),
        on_click=on_click,
    )
