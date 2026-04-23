import flet as ft

from core.theme import (
    theme_color,
    BORDER_RADIUS_LG,
    SPACING_LG,
)


def stat_card(
    title: str,
    value: str,
    description: str | None = None,
    icon: str | None = None,
) -> ft.Control:
    header_controls = [
        ft.Text(title, size=13, color=theme_color("text_muted")),
    ]

    if icon:
        header_controls.append(ft.Icon(icon, size=20, color=theme_color("primary")))

    content = [
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=header_controls,
        ),
        ft.Text(
            value,
            size=28,
            weight=ft.FontWeight.BOLD,
            color=theme_color("text_primary"),
        ),
    ]

    if description:
        content.append(
            ft.Text(description, size=13, color=theme_color("text_secondary"))
        )

    return ft.Container(
        expand=True,
        padding=SPACING_LG,
        border_radius=BORDER_RADIUS_LG,
        bgcolor=theme_color("card"),
        border=ft.border.all(1, theme_color("border")),
        content=ft.Column(spacing=8, controls=content),
    )
