import flet as ft

from core.theme import viewport_width


def data_table_viewport(
    page: ft.Page,
    content: ft.Control,
    min_width: int = 960,
) -> ft.Control:
    is_overflowing = viewport_width(page) < min_width

    if not is_overflowing:
        return ft.Container(
            expand=True,
            content=content,
        )

    return ft.Row(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Container(
                width=min_width,
                content=content,
            )
        ],
    )
