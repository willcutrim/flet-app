import flet as ft

from core.theme import theme_color


def PageHeader(
    title: str,
    subtitle: str | None = None,
    actions: list[ft.Control] | None = None,
) -> ft.Control:
    title_area = ft.Column(
        spacing=4,
        controls=[
            ft.Text(
                title,
                size=28,
                weight=ft.FontWeight.BOLD,
                color=theme_color("text_primary"),
            ),
        ],
    )

    if subtitle:
        title_area.controls.append(
            ft.Text(
                subtitle,
                size=14,
                color=theme_color("text_muted"),
            )
        )

    return ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.START,
        controls=[
            title_area,
            ft.Row(spacing=8, controls=actions or []),
        ],
    )
