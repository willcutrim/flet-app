import flet as ft

from core.theme import BORDER_RADIUS_MD, theme_color


def SearchField(
    hint_text: str = "Buscar...",
    on_change=None,
) -> ft.Control:
    return ft.TextField(
        height=44,
        width=320,
        hint_text=hint_text,
        prefix_icon=ft.Icons.SEARCH,
        border_radius=BORDER_RADIUS_MD,
        border_color=theme_color("border"),
        focused_border_color=theme_color("primary"),
        color=theme_color("text_primary"),
        on_change=on_change,
    )
