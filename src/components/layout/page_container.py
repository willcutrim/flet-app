import flet as ft

from core.theme import (
    SPACING_MD,
    theme_color,
    is_mobile_layout,
)


def responsive_field_row(
    page: ft.Page,
    *controls: ft.Control,
    spacing: int = SPACING_MD,
) -> ft.Control:
    column_sizes = _field_columns(len(controls))

    return ft.ResponsiveRow(
        spacing=spacing,
        run_spacing=spacing,
        controls=[
            ft.Container(col=column_sizes[index], content=control)
            for index, control in enumerate(controls)
        ],
    )


def responsive_action_row(
    page: ft.Page,
    *controls: ft.Control,
    alignment: ft.MainAxisAlignment = ft.MainAxisAlignment.END,
    spacing: int = 12,
) -> ft.Control:
    gap = 10 if is_mobile_layout(page) else spacing

    return ft.Row(
        wrap=True,
        spacing=gap,
        run_spacing=gap,
        alignment=alignment,
        controls=list(controls),
    )


def responsive_info_row(
    page: ft.Page,
    label: str,
    value_control: ft.Control,
    label_width: int = 180,
) -> ft.Control:
    label_text = ft.Text(label, size=13, color=theme_color("text_muted"))

    if is_mobile_layout(page):
        return ft.Column(
            spacing=4,
            controls=[
                label_text,
                value_control,
            ],
        )

    return ft.Row(
        spacing=12,
        vertical_alignment=ft.CrossAxisAlignment.START,
        controls=[
            ft.Container(width=label_width, content=label_text),
            ft.Container(expand=True, content=value_control),
        ],
    )


def _field_columns(count: int) -> list[dict[str, int]]:
    if count <= 1:
        return [{"xs": 12}]

    if count == 2:
        return [{"xs": 12, "md": 6}, {"xs": 12, "md": 6}]

    if count == 3:
        return [{"xs": 12, "sm": 6, "xl": 4}] * 3

    return [{"xs": 12, "sm": 6, "xl": 3}] * count
