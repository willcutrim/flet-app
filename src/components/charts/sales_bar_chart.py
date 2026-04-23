import flet as ft

from core.theme import BORDER_RADIUS_MD, SPACING_SM, theme_color


def sales_bar_chart(data: list[dict]) -> ft.Control:
    if not data:
        return _empty_chart("Sem vendas no periodo.")

    max_total = max(_chart_value(item) for item in data) or 1

    return ft.Column(
        spacing=14,
        controls=[
            ft.Row(
                height=178,
                spacing=SPACING_SM,
                vertical_alignment=ft.CrossAxisAlignment.END,
                controls=[
                    _bar_item(item, max_total)
                    for item in data
                ],
            ),
            ft.Text(
                "Volume financeiro por dia",
                size=12,
                color=theme_color("text_muted"),
            ),
        ],
    )


def _bar_item(item: dict, max_total: float) -> ft.Control:
    total = _chart_value(item)
    sales_count = int(_safe_float(item.get("sales_count")))
    height = max(18, int((total / max_total) * 108))

    return ft.Container(
        expand=True,
        content=ft.Column(
            spacing=6,
            alignment=ft.MainAxisAlignment.END,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    _format_compact_money(total),
                    size=11,
                    color=theme_color("text_secondary"),
                    overflow=ft.TextOverflow.ELLIPSIS,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(
                    width=30,
                    height=height,
                    border_radius=BORDER_RADIUS_MD,
                    bgcolor=theme_color("primary"),
                    tooltip=f"{sales_count} vendas",
                ),
                ft.Text(
                    str(item.get("label") or ""),
                    size=12,
                    color=theme_color("text_muted"),
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        ),
    )


def _empty_chart(message: str) -> ft.Control:
    return ft.Container(
        height=178,
        alignment=ft.Alignment.CENTER,
        content=ft.Text(message, size=13, color=theme_color("text_muted")),
    )


def _safe_float(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0


def _chart_value(item: dict) -> float:
    return _safe_float(item.get("value", item.get("total")))


def _format_compact_money(value: float) -> str:
    if value >= 1000:
        return f"R$ {value / 1000:.1f}k".replace(".", ",")

    return f"R$ {value:.0f}"
