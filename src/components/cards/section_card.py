import flet as ft

from core.theme import (
    theme_color,
    BORDER_RADIUS_LG,
    SPACING_LG,
)


def section_card(
    content: ft.Control | list[ft.Control],
    title: str | None = None,
    subtitle: str | None = None,
) -> ft.Control:
    controls = []

    if title:
        controls.append(
            ft.Column(
                spacing=4,
                controls=[
                    ft.Text(
                        title,
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=theme_color("text_primary"),
                    ),
                    ft.Text(subtitle, size=13, color=theme_color("text_muted"))
                    if subtitle
                    else ft.Container(),
                ],
            )
        )

    if isinstance(content, list):
        controls.extend(content)
    else:
        controls.append(content)

    return ft.Container(
        padding=SPACING_LG,
        border_radius=BORDER_RADIUS_LG,
        bgcolor=theme_color("card"),
        border=ft.border.all(1, theme_color("border")),
        content=ft.Column(spacing=16, controls=controls),
    )
