import flet as ft

from core.theme import theme_color


def page_header(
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

    return ft.ResponsiveRow(
        spacing=16,
        run_spacing=12,
        controls=[
            ft.Container(
                col={"xs": 12, "lg": 7},
                content=title_area,
            ),
            ft.Container(
                col={"xs": 12, "lg": 5},
                content=ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    alignment=ft.MainAxisAlignment.END,
                    controls=actions or [],
                ),
            ),
        ],
    )
