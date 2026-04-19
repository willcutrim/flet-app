import flet as ft

from core.theme import (
    theme_color,
    BORDER_RADIUS_MD,
)


TOAST_COLOR_KEYS = {
    "info": "primary",
    "success": "success",
    "warning": "warning",
    "error": "error",
}

TOAST_ICONS = {
    "info": ft.Icons.INFO,
    "success": ft.Icons.CHECK_CIRCLE,
    "warning": ft.Icons.WARNING,
    "error": ft.Icons.ERROR,
}


def show_toast(page: ft.Page, message: str, kind: str = "info") -> None:
    color = theme_color(TOAST_COLOR_KEYS.get(kind, "primary"))
    icon = TOAST_ICONS.get(kind, ft.Icons.INFO)

    toast = ft.SnackBar(
        content=ft.Row(
            spacing=10,
            controls=[
                ft.Icon(icon, size=18, color=color),
                ft.Text(
                    message,
                    size=14,
                    color=theme_color("text_primary"),
                    expand=True,
                ),
            ],
        ),
        bgcolor=theme_color("card"),
        behavior=ft.SnackBarBehavior.FLOATING,
        show_close_icon=True,
        close_icon_color=theme_color("text_primary"),
        duration=3500,
        shape=ft.RoundedRectangleBorder(radius=BORDER_RADIUS_MD),
    )

    page.show_dialog(toast)
